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


@dataclass(frozen=True)
class Migration:
    version: int
    name: str
    apply: Callable[[sqlite3.Connection], None]


MIGRATIONS: List[Migration] = [
    Migration(1, "audit_log et second_confirme_le", _baseline_v1),
    Migration(2, "requirement_meta (métadonnées des exigences)", _requirement_meta_v2),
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
