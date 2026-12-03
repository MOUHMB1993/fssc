"""Lightweight, transactional schema migrations for data/fssc.db.

- The schema version is stored in PRAGMA user_version (the existing database starts at 0).
- Each migration is numbered and runs only once.
- A migration runs in its own transaction: if it fails, the database is rolled back and
  the version is not changed.
- Every attempt is recorded in the table schema_migrations, so an interrupted or failed
  attempt is visible in the status command and blocks further migrations until checked.
- Migrations never delete data. The pre-migration backup is made by the caller (see backup.py).
"""

import sqlite3
from dataclasses import dataclass
from datetime import datetime
from typing import Callable, List, Optional


class MigrationError(RuntimeError):
    pass


def _baseline_v1(conn: sqlite3.Connection) -> None:
    """Version 1: audit trail table and the second-confirmation column (both idempotent)."""
    conn.execute("""CREATE TABLE IF NOT EXISTS audit_log (
        id INTEGER PRIMARY KEY,
        created_at TEXT NOT NULL,
        operator TEXT NOT NULL,
        action TEXT NOT NULL,
        entity TEXT NOT NULL,
        entity_id INTEGER,
        detail TEXT)""")
    if _table_exists(conn, "evidence_links"):
        columns = {row[1] for row in conn.execute("PRAGMA table_info(evidence_links)")}
        if "second_confirme_le" not in columns:
            conn.execute("ALTER TABLE evidence_links ADD COLUMN second_confirme_le TEXT")


def _requirement_meta_v2(conn: sqlite3.Connection) -> None:
    """Version 2: metadata of each requirement (edition, language, category, applicability).

    Keyed like `clauses`, so no existing row is changed. Existing clauses receive their edition
    from the referentiel name; applicability stays 'à vérifier' until the user confirms it.
    """
    conn.execute("""CREATE TABLE IF NOT EXISTS requirement_meta (
        referentiel TEXT NOT NULL,
        numero TEXT NOT NULL,
        edition TEXT,
        langue TEXT,
        categorie TEXT NOT NULL DEFAULT 'exigence officielle',
        applicabilite TEXT NOT NULL DEFAULT 'à vérifier',
        verification TEXT NOT NULL DEFAULT 'à valider',
        PRIMARY KEY (referentiel, numero))""")
    if _table_exists(conn, "clauses"):
        conn.execute("""INSERT OR IGNORE INTO requirement_meta (referentiel, numero, edition, langue)
            SELECT referentiel, numero,
              CASE WHEN referentiel LIKE 'ISO 22000%' THEN 'ISO 22000:2018, deuxième édition 2018-06'
                   WHEN referentiel LIKE 'FSSC 22000 v7%' THEN 'FSSC 22000 Version 7.0, mai 2026'
                   ELSE NULL END,
              CASE WHEN referentiel LIKE 'ISO 22000%' THEN 'fr'
                   WHEN referentiel LIKE 'FSSC 22000 v7%' THEN 'en'
                   ELSE NULL END
            FROM clauses""")


def _documents_v3(conn: sqlite3.Connection) -> None:
    """Version 3: managed documents, their revisions and their links to requirements.

    `documents` (the indexed files) is not changed: managed documents point to it by rel_path.
    An approved revision is frozen: a trigger refuses any UPDATE or DELETE of it.
    """
    conn.execute("""CREATE TABLE IF NOT EXISTS documents_managed (
        rel_path TEXT PRIMARY KEY,
        code TEXT UNIQUE NOT NULL,
        titre TEXT NOT NULL,
        categorie TEXT,
        service TEXT,
        proprietaire TEXT,
        statut TEXT NOT NULL DEFAULT 'DRAFT'
            CHECK (statut IN ('DRAFT', 'UNDER_REVIEW', 'APPROVED', 'OBSOLETE')),
        created_at TEXT NOT NULL)""")
    conn.execute("""CREATE TABLE IF NOT EXISTS document_revisions (
        id INTEGER PRIMARY KEY,
        rel_path TEXT NOT NULL,
        version INTEGER NOT NULL,
        kind TEXT NOT NULL CHECK (kind IN ('APPROVED', 'PROPOSAL')),
        statut TEXT NOT NULL CHECK (statut IN ('DRAFT', 'APPROVED')),
        created_at TEXT NOT NULL,
        author TEXT NOT NULL,
        summary TEXT,
        sha256 TEXT,
        stored_path TEXT,
        frozen INTEGER NOT NULL DEFAULT 0,
        UNIQUE (rel_path, version))""")
    conn.execute("""CREATE TRIGGER IF NOT EXISTS revision_frozen_no_update
        BEFORE UPDATE ON document_revisions WHEN OLD.frozen = 1
        BEGIN SELECT RAISE(ABORT, 'révision figée : modification interdite'); END""")
    conn.execute("""CREATE TRIGGER IF NOT EXISTS revision_no_delete
        BEFORE DELETE ON document_revisions
        BEGIN SELECT RAISE(ABORT, 'révision non supprimable'); END""")
    conn.execute("""CREATE TABLE IF NOT EXISTS requirement_document_links (
        id INTEGER PRIMARY KEY,
        referentiel TEXT NOT NULL,
        numero TEXT NOT NULL,
        rel_path TEXT NOT NULL,
        created_at TEXT NOT NULL,
        UNIQUE (referentiel, numero, rel_path))""")


def _learning_v4(conn: sqlite3.Connection) -> None:
    """Version 4: learning state per lesson, and an append-only history of assessments.

    Existing best scores are kept. Each existing score becomes one history entry, and the lesson
    is marked TERMINEE only if that score reaches two thirds (the rule in fssc/learning/competency.py).
    """
    conn.execute("""CREATE TABLE IF NOT EXISTS learning_progress (
        lesson_id TEXT PRIMARY KEY,
        best_score INTEGER NOT NULL,
        total INTEGER NOT NULL,
        last_at TEXT NOT NULL)""")
    conn.execute("""CREATE TABLE IF NOT EXISTS learning_assessments (
        id INTEGER PRIMARY KEY,
        lesson_id TEXT NOT NULL,
        kind TEXT NOT NULL CHECK (kind IN ('QUIZ', 'PRATIQUE')),
        score INTEGER NOT NULL,
        total INTEGER NOT NULL,
        passed INTEGER NOT NULL,
        evaluator TEXT NOT NULL,
        taken_at TEXT NOT NULL,
        note TEXT)""")
    conn.execute("""CREATE TRIGGER IF NOT EXISTS learning_assessment_no_update
        BEFORE UPDATE ON learning_assessments
        BEGIN SELECT RAISE(ABORT, 'historique non modifiable'); END""")
    conn.execute("""CREATE TRIGGER IF NOT EXISTS learning_assessment_no_delete
        BEFORE DELETE ON learning_assessments
        BEGIN SELECT RAISE(ABORT, 'historique non supprimable'); END""")
    columns = {row[1] for row in conn.execute("PRAGMA table_info(learning_progress)")}
    added = [
        ("statut", "TEXT NOT NULL DEFAULT 'OUVERTE'"),
        ("opened_at", "TEXT"),
        ("completed_at", "TEXT"),
        ("theorie_validee", "INTEGER NOT NULL DEFAULT 0"),
        ("pratique_statut", "TEXT NOT NULL DEFAULT 'NON_EVALUEE'"),
    ]
    for name, ddl in added:
        if name not in columns:
            conn.execute(f"ALTER TABLE learning_progress ADD COLUMN {name} {ddl}")
    rows = conn.execute(
        "SELECT lesson_id, best_score, total, last_at FROM learning_progress lp "
        "WHERE NOT EXISTS (SELECT 1 FROM learning_assessments a WHERE a.lesson_id = lp.lesson_id)"
    ).fetchall()
    for lesson_id, best, total, last_at in rows:
        passed = 1 if total and best * 3 >= total * 2 else 0
        conn.execute(
            "INSERT INTO learning_assessments (lesson_id, kind, score, total, passed, evaluator, taken_at, note) "
            "VALUES (?, 'QUIZ', ?, ?, ?, 'historique avant migration 4', ?, 'meilleur score conservé')",
            (lesson_id, best, total, passed, last_at),
        )
        conn.execute(
            "UPDATE learning_progress SET statut=?, theorie_validee=?, completed_at=?, opened_at=? "
            "WHERE lesson_id=?",
            ("TERMINEE" if passed else "EN_COURS", passed, last_at if passed else None, last_at, lesson_id),
        )


@dataclass(frozen=True)
class Migration:
    version: int
    name: str
    apply: Callable[[sqlite3.Connection], None]


MIGRATIONS: List[Migration] = [
    Migration(1, "audit_log et second_confirme_le", _baseline_v1),
    Migration(2, "requirement_meta (métadonnées des exigences)", _requirement_meta_v2),
    Migration(3, "documents gérés, révisions figées, liens exigence-document", _documents_v3),
    Migration(4, "progression de formation et historique des évaluations", _learning_v4),
]

META_SQL = """CREATE TABLE IF NOT EXISTS schema_migrations (
    id INTEGER PRIMARY KEY,
    version INTEGER NOT NULL,
    name TEXT NOT NULL,
    status TEXT NOT NULL,
    started_at TEXT NOT NULL,
    finished_at TEXT,
    error TEXT)"""


def current_version(conn: sqlite3.Connection) -> int:
    return conn.execute("PRAGMA user_version").fetchone()[0]


def pending(conn: sqlite3.Connection, migrations: Optional[List[Migration]] = None) -> List[Migration]:
    migrations = MIGRATIONS if migrations is None else migrations
    now = current_version(conn)
    return [m for m in migrations if m.version > now]


def interrupted(conn: sqlite3.Connection) -> Optional[tuple]:
    """Return the last attempt if it is still marked 'running' (crash during migration)."""
    if not _table_exists(conn, "schema_migrations"):
        return None
    row = conn.execute(
        "SELECT version, name, started_at FROM schema_migrations WHERE status='running' ORDER BY id DESC LIMIT 1"
    ).fetchone()
    return row


def last_failure(conn: sqlite3.Connection) -> Optional[tuple]:
    if not _table_exists(conn, "schema_migrations"):
        return None
    return conn.execute(
        "SELECT version, name, started_at, error FROM schema_migrations WHERE status='failed' ORDER BY id DESC LIMIT 1"
    ).fetchone()


def status(conn: sqlite3.Connection, migrations: Optional[List[Migration]] = None) -> dict:
    migrations = MIGRATIONS if migrations is None else migrations
    return {
        "version": current_version(conn),
        "latest": max((m.version for m in migrations), default=0),
        "pending": [(m.version, m.name) for m in pending(conn, migrations)],
        "interrupted": interrupted(conn),
        "last_failure": last_failure(conn),
    }


def migrate(conn: sqlite3.Connection, migrations: Optional[List[Migration]] = None) -> List[int]:
    """Apply pending migrations in order. Returns the versions applied.

    The caller must have made a pre-migration backup when migrations are pending.
    Raises MigrationError if an earlier attempt was interrupted or if a migration fails.
    """
    migrations = MIGRATIONS if migrations is None else migrations
    conn.isolation_level = None  # explicit transactions below
    conn.execute(META_SQL)
    stuck = interrupted(conn)
    if stuck:
        raise MigrationError(
            f"Une migration précédente (version {stuck[0]}, {stuck[1]}) était en cours au lancement "
            f"du {stuck[2]} et ne s'est pas terminée. Vérifiez la base avant de continuer."
        )
    applied = []
    for m in pending(conn, migrations):
        started = datetime.now().isoformat(timespec="seconds")
        cur = conn.execute(
            "INSERT INTO schema_migrations (version, name, status, started_at) VALUES (?, ?, 'running', ?)",
            (m.version, m.name, started),
        )
        attempt_id = cur.lastrowid
        try:
            conn.execute("BEGIN IMMEDIATE")
            m.apply(conn)
            conn.execute(f"PRAGMA user_version = {int(m.version)}")
            conn.execute("UPDATE schema_migrations SET status='ok', finished_at=? WHERE id=?",
                         (datetime.now().isoformat(timespec="seconds"), attempt_id))
            conn.execute("COMMIT")
        except Exception as exc:  # any failure: roll back, record, stop
            if conn.in_transaction:
                conn.execute("ROLLBACK")
            conn.execute(
                "UPDATE schema_migrations SET status='failed', finished_at=?, error=? WHERE id=?",
                (datetime.now().isoformat(timespec="seconds"), f"{type(exc).__name__}: {exc}", attempt_id),
            )
            raise MigrationError(f"Échec de la migration {m.version} ({m.name}) : {exc}") from exc
        applied.append(m.version)
    return applied


def _table_exists(conn: sqlite3.Connection, name: str) -> bool:
    return conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (name,)).fetchone() is not None
