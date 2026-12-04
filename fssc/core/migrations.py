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


_PATHS_V5 = [
    ("P1", 1, "Fondamentaux de la sécurité des denrées", "A_CONSTRUIRE"),
    ("P2", 2, "Maîtrise HACCP", "EN_COURS"),
    ("P3", 3, "ISO 22000:2018", "EN_COURS"),
    ("P4", 4, "FSSC 22000 version 7", "EN_COURS"),
    ("P5", 5, "ISO 22002-1:2025 et ISO 22002-100:2025", "A_CONSTRUIRE"),
    ("P6", 6, "Management avancé de la sécurité des denrées", "EN_COURS"),
    ("P7", 7, "Compétences professionnelles en audit", "EN_COURS"),
]

_MODULES_V5 = [
    ("M2-1", "P2", 1, "PRP, PRPo et CCP"),
    ("M2-2", "P2", 2, "Principes HACCP"),
    ("M3-1", "P3", 1, "Structure et approche processus (clauses 4 à 10)"),
    ("M4-1", "P4", 1, "Fraude et défense des aliments (2.5.3, 2.5.4)"),
    ("M4-2", "P4", 2, "Allergènes, traçabilité et rappel (2.5.6, 2.5.14, 8.3)"),
    ("M4-3", "P4", 3, "Fournisseurs, services et étiquetage (2.5.1, 2.5.2, 2.5.5)"),
    ("M4-4", "P4", 4, "Environnement et culture (2.5.7, 2.5.8)"),
    ("M4-5", "P4", 5, "Contrôle, transport et entrepôts (2.5.9, 2.5.10)"),
    ("M4-6", "P4", 6, "Contamination croisée, vérification et libération (2.5.11 à 2.5.13)"),
    ("M4-7", "P4", 7, "Équipements, pertes et communication (2.5.15 à 2.5.17)"),
    ("M6-1", "P6", 1, "Revue, audit et amélioration (9.2, 9.3, 10.1)"),
    ("M7-1", "P7", 1, "Fonction centrale et audit interne (2.5.18)"),
]

_ISO = ("ISO 22000:2018", "deuxième édition 2018-06 (FR)")
_FSSC = ("FSSC 22000 v7", "Version 7.0, mai 2026 (EN)")
_MIXED = ("ISO 22000:2018 ; FSSC 22000 v7", "2018-06 (FR) ; Version 7.0, mai 2026 (EN)")

# The 12 existing lessons (fssc/learning/content.py), placed in a module. Titles and clauses are
# copied, not changed. Every lesson starts as EN_ATTENTE_REVUE: no page or source is recorded yet.
_LESSONS_V5 = [
    ("s1-structure", "M3-1", 1, "Structure d'ISO 22000 et approche processus", _ISO, "4;5;6;7;8;9;10"),
    ("s2-prp-prpo-ccp", "M2-1", 1, "PRP, PRPo et CCP", _ISO, "8"),
    ("s3-haccp", "M2-2", 1, "Les 7 principes HACCP", _ISO, "8"),
    ("s4-defense-fraude", "M4-1", 1, "Défense des aliments et fraude alimentaire", _FSSC, "2.5.3;2.5.4"),
    ("s5-allergenes-tracabilite", "M4-2", 1, "Allergènes, traçabilité et rappel", _MIXED, "2.5.6;2.5.14;8.3"),
    ("s6-actions-revue", "M6-1", 1, "Actions correctives, audit interne et revue de direction", _ISO, "9.2;9.3;10.1"),
    ("s7-fournisseurs-etiquetage", "M4-3", 1, "Fournisseurs, services, étiquetage et logo", _FSSC, "2.5.1;2.5.2;2.5.5"),
    ("s8-environnement-culture", "M4-4", 1, "Surveillance environnementale et culture de sécurité", _FSSC, "2.5.7;2.5.8"),
    ("s9-controle-transport", "M4-5", 1, "Contrôle qualité, transport et entrepôts", _FSSC, "2.5.9;2.5.10"),
    ("s10-croisee-verification-liberation", "M4-6", 1, "Contamination croisée, vérification des PRP et libération", _FSSC, "2.5.11;2.5.12;2.5.13"),
    ("s11-equipements-pertes-communication", "M4-7", 1, "Équipements de mesure, pertes et communication", _FSSC, "2.5.15;2.5.16;2.5.17"),
    ("s12-fonction-centrale-audit", "M7-1", 1, "Fonction centrale et audit interne", _FSSC, "2.5.18;2.5.18.1;2.5.18.2"),
]


def _academy_v5(conn: sqlite3.Connection) -> None:
    """Version 5: learning academy structure (paths, modules, lessons, questions, attempts).

    Adds tables only, plus one nullable column on learning_progress. Existing progress and the
    assessment history are not changed. The 12 existing lessons are placed in modules; their
    content stays in fssc/learning/content.py. Attempts are append-only, like the assessments.
    """
    conn.execute("""CREATE TABLE IF NOT EXISTS learning_paths (
        id TEXT PRIMARY KEY,
        ordre INTEGER NOT NULL,
        titre TEXT NOT NULL,
        statut TEXT NOT NULL DEFAULT 'A_CONSTRUIRE'
            CHECK (statut IN ('A_CONSTRUIRE', 'EN_COURS', 'COMPLET')))""")
    conn.execute("""CREATE TABLE IF NOT EXISTS learning_modules (
        id TEXT PRIMARY KEY,
        path_id TEXT NOT NULL REFERENCES learning_paths(id),
        ordre INTEGER NOT NULL,
        titre TEXT NOT NULL,
        UNIQUE (path_id, ordre))""")
    conn.execute("""CREATE TABLE IF NOT EXISTS learning_lessons (
        id TEXT PRIMARY KEY,
        module_id TEXT NOT NULL REFERENCES learning_modules(id),
        ordre INTEGER NOT NULL,
        titre TEXT NOT NULL,
        norme TEXT,
        edition TEXT,
        clauses TEXT,
        source_document TEXT,
        source_page TEXT,
        niveau TEXT CHECK (niveau IN ('DEBUTANT', 'INTERMEDIAIRE', 'AVANCE', 'EXPERT')),
        duree_min INTEGER,
        statut_verification TEXT NOT NULL DEFAULT 'EN_ATTENTE_REVUE'
            CHECK (statut_verification IN ('EN_ATTENTE_REVUE', 'VERIFIEE', 'A_REVOIR')),
        date_revue TEXT,
        UNIQUE (module_id, ordre))""")
    conn.execute("""CREATE TABLE IF NOT EXISTS learning_questions (
        id INTEGER PRIMARY KEY,
        lesson_id TEXT NOT NULL REFERENCES learning_lessons(id),
        niveau TEXT CHECK (niveau IN ('DEBUTANT', 'INTERMEDIAIRE', 'AVANCE', 'EXPERT')),
        type TEXT NOT NULL CHECK (type IN ('CHOIX', 'MULTIPLE', 'VRAI_FAUX', 'SCENARIO')),
        enonce TEXT NOT NULL,
        options TEXT,
        bonnes_reponses TEXT NOT NULL,
        explication TEXT,
        reference TEXT,
        statut_verification TEXT NOT NULL DEFAULT 'EN_ATTENTE_REVUE')""")
    conn.execute("""CREATE TABLE IF NOT EXISTS learning_attempts (
        id INTEGER PRIMARY KEY,
        lesson_id TEXT NOT NULL,
        question_id INTEGER,
        reponse TEXT,
        correcte INTEGER NOT NULL,
        taken_at TEXT NOT NULL)""")
    conn.execute("""CREATE TRIGGER IF NOT EXISTS learning_attempt_no_update
        BEFORE UPDATE ON learning_attempts
        BEGIN SELECT RAISE(ABORT, 'tentative non modifiable'); END""")
    conn.execute("""CREATE TRIGGER IF NOT EXISTS learning_attempt_no_delete
        BEFORE DELETE ON learning_attempts
        BEGIN SELECT RAISE(ABORT, 'tentative non supprimable'); END""")
    columns = {row[1] for row in conn.execute("PRAGMA table_info(learning_progress)")}
    if "derniere_position" not in columns:
        conn.execute("ALTER TABLE learning_progress ADD COLUMN derniere_position TEXT")
    conn.executemany("INSERT OR IGNORE INTO learning_paths (id, ordre, titre, statut) VALUES (?, ?, ?, ?)", _PATHS_V5)
    conn.executemany("INSERT OR IGNORE INTO learning_modules (id, path_id, ordre, titre) VALUES (?, ?, ?, ?)",
                     _MODULES_V5)
    conn.executemany(
        "INSERT OR IGNORE INTO learning_lessons (id, module_id, ordre, titre, norme, edition, clauses) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        [(lid, mod, ordre, titre, norme, edition, clauses)
         for lid, mod, ordre, titre, (norme, edition), clauses in _LESSONS_V5])


def rollback_v5(conn: sqlite3.Connection) -> None:
    """Undo version 5 on a copy of the database (tests and manual recovery only; never automatic).

    Drops only the tables and column added by version 5. learning_progress rows and the
    learning_assessments history are kept. The version is set back to 4.
    """
    conn.execute("DROP TRIGGER IF EXISTS learning_attempt_no_update")
    conn.execute("DROP TRIGGER IF EXISTS learning_attempt_no_delete")
    conn.execute("DROP TABLE IF EXISTS learning_attempts")
    conn.execute("DROP TABLE IF EXISTS learning_questions")
    conn.execute("DROP TABLE IF EXISTS learning_lessons")
    conn.execute("DROP TABLE IF EXISTS learning_modules")
    conn.execute("DROP TABLE IF EXISTS learning_paths")
    columns = {row[1] for row in conn.execute("PRAGMA table_info(learning_progress)")}
    if "derniere_position" in columns:
        conn.execute("ALTER TABLE learning_progress DROP COLUMN derniere_position")
    conn.execute("PRAGMA user_version = 4")
    conn.commit()


_ISO_MODULES_V6 = [
    ("M3-2", "P3", 2, "Chapitre 4 : contexte de l'organisme"),
    ("M3-3", "P3", 3, "Chapitre 5 : leadership"),
    ("M3-4", "P3", 4, "Chapitre 6 : planification"),
    ("M3-5", "P3", 5, "Chapitre 7 : support"),
    ("M3-6", "P3", 6, "Chapitre 8 : réalisation des activités opérationnelles"),
    ("M3-7", "P3", 7, "Chapitre 9 : évaluation des performances"),
    ("M3-8", "P3", 8, "Chapitre 10 : amélioration"),
]

_ISO_LESSONS_V6 = [
    ("iso-c4-contexte", "M3-2", "Chapitre 4 : contexte de l'organisme", "4;4.1;4.2;4.3;4.4"),
    ("iso-c5-leadership", "M3-3", "Chapitre 5 : leadership", "5;5.1;5.2;5.3"),
    ("iso-c6-planification", "M3-4", "Chapitre 6 : planification", "6;6.1;6.2;6.3"),
    ("iso-c7-support", "M3-5", "Chapitre 7 : support", "7;7.1;7.2;7.3;7.4;7.5"),
    ("iso-c8-realisation", "M3-6", "Chapitre 8 : réalisation des activités opérationnelles",
     "8;8.1;8.2;8.3;8.4;8.5;8.6;8.7;8.8;8.9"),
    ("iso-c9-evaluation", "M3-7", "Chapitre 9 : évaluation des performances",
     "9;9.1;9.1.1;9.1.2;9.2;9.3;9.3.1;9.3.2;9.3.3"),
    ("iso-c10-amelioration", "M3-8", "Chapitre 10 : amélioration", "10;10.1;10.2;10.3"),
]


def _academy_seed_v6(conn: sqlite3.Connection) -> None:
    """Version 6: seven lessons, one per chapter of ISO 22000:2018 (4 to 10), in path 3.

    Data only: no table is changed. Each lesson starts as EN_ATTENTE_REVUE.
    """
    conn.executemany("INSERT OR IGNORE INTO learning_modules (id, path_id, ordre, titre) VALUES (?, ?, ?, ?)",
                     _ISO_MODULES_V6)
    conn.executemany(
        "INSERT OR IGNORE INTO learning_lessons (id, module_id, ordre, titre, norme, edition, clauses) "
        "VALUES (?, ?, 1, ?, ?, ?, ?)",
        [(lid, mod, titre, _ISO[0], _ISO[1], clauses) for lid, mod, titre, clauses in _ISO_LESSONS_V6])


# The 19 lessons that existed when migration 7 was written. Frozen: later lessons have their own migration.
LEGACY_QUESTION_LESSONS = (
    "s1-structure", "s2-prp-prpo-ccp", "s3-haccp", "s4-defense-fraude", "s5-allergenes-tracabilite",
    "s6-actions-revue", "s7-fournisseurs-etiquetage", "s8-environnement-culture", "s9-controle-transport",
    "s10-croisee-verification-liberation", "s11-equipements-pertes-communication",
    "s12-fonction-centrale-audit", "iso-c4-contexte", "iso-c5-leadership", "iso-c6-planification",
    "iso-c7-support", "iso-c8-realisation", "iso-c9-evaluation", "iso-c10-amelioration",
)


def _question_bank_v7(conn: sqlite3.Connection) -> None:
    """Version 7: question bank. Each existing question is stored once, with a stable code.

    The code is '<lesson_id>-q<n>' (n = 1-based position in the lesson). Text, options, the correct
    answer (as a list of option positions), the explanation and the lesson's clauses are copied as
    they are in fssc/learning/content.py. Attempts and assessments are not touched. Existing questions
    are single-answer (CHOIX); the content stays EN_ATTENTE_REVUE.
    """
    import json
    from fssc.learning import content

    columns = {row[1] for row in conn.execute("PRAGMA table_info(learning_questions)")}
    if "code" not in columns:
        conn.execute("ALTER TABLE learning_questions ADD COLUMN code TEXT")
    conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS learning_questions_code ON learning_questions(code)")
    known = {row[0] for row in conn.execute("SELECT id FROM learning_lessons")}
    for lesson in content.LESSONS:
        if lesson["id"] not in LEGACY_QUESTION_LESSONS:
            continue
        if lesson["id"] not in known:
            raise RuntimeError(f"leçon absente de la structure : {lesson['id']}")
        clauses = ";".join(lesson["clauses"])
        for position, question in enumerate(lesson["questions"], start=1):
            conn.execute(
                "INSERT INTO learning_questions (lesson_id, type, enonce, options, bonnes_reponses, "
                "explication, reference, statut_verification, code) "
                "VALUES (?, 'CHOIX', ?, ?, ?, ?, ?, 'EN_ATTENTE_REVUE', ?)",
                (lesson["id"], question["q"], json.dumps(question["options"], ensure_ascii=False),
                 json.dumps([question["bonne"]]), question.get("explication", ""), clauses,
                 f"{lesson['id']}-q{position}"),
            )


def _haccp_structure_v8(conn: sqlite3.Connection) -> None:
    """Version 8: path P2 (Maîtrise HACCP) gets ten modules (M2-3 to M2-12), one lesson each,
    and the questions of those lessons. The lessons come from CXC 1-1969 (révision 2022), so they carry
    a source document and pages instead of ISO/FSSC clause numbers. Existing rows are not changed.
    """
    import json
    from fssc.learning import content_haccp

    conn.executemany(
        "INSERT INTO learning_modules (id, path_id, ordre, titre) VALUES (?, 'P2', ?, ?)",
        [(mid, int(mid.split("-")[1]), titre) for mid, titre in content_haccp.HACCP_MODULES])
    for lesson in content_haccp.HACCP_LESSONS:
        conn.execute(
            "INSERT INTO learning_lessons (id, module_id, ordre, titre, norme, edition, clauses, "
            "source_document, source_page) VALUES (?, ?, 1, ?, ?, ?, '', ?, ?)",
            (lesson["id"], lesson["module"], lesson["titre"], content_haccp.CODEX_NORME,
             content_haccp.CODEX_EDITION, content_haccp.CODEX_DOCUMENT, lesson["source_page"]))
        for position, question in enumerate(lesson["questions"], start=1):
            conn.execute(
                "INSERT INTO learning_questions (lesson_id, type, enonce, options, bonnes_reponses, "
                "explication, reference, statut_verification, code) "
                "VALUES (?, 'CHOIX', ?, ?, ?, ?, ?, 'EN_ATTENTE_REVUE', ?)",
                (lesson["id"], question["q"], json.dumps(question["options"], ensure_ascii=False),
                 json.dumps([question["bonne"]]), question["explication"], question["reference"],
                 f"{lesson['id']}-q{position}"),
            )


def _fundamentals_v9(conn: sqlite3.Connection) -> None:
    """Version 9: path P1 (Fondamentaux de la sécurité des denrées) gets seven modules (M1-1 to M1-7),
    one lesson each, and their questions. Sources: CXC 1-1969 (révision 2022) and the FSSC 22000 v6
    culture guidance, so lessons carry source pages, not database clauses. Path P1 moves to EN_COURS.
    Existing rows are not changed.
    """
    import json
    from fssc.learning import content_fondamentaux as cf

    conn.executemany(
        "INSERT INTO learning_modules (id, path_id, ordre, titre) VALUES (?, 'P1', ?, ?)",
        [(mid, int(mid.split("-")[1]), titre) for mid, titre in cf.FONDAMENTAUX_MODULES])
    for lesson in cf.FONDAMENTAUX_LESSONS:
        document = cf.GUIDE_CULTURE_DOCUMENT if lesson["id"] == "fund-culture" else cf.CODEX_DOCUMENT
        norme = "Guide FSSC 22000 v6" if lesson["id"] == "fund-culture" else cf.CODEX_NORME
        edition = "juillet 2023" if lesson["id"] == "fund-culture" else cf.CODEX_EDITION
        if lesson["id"] == "fund-sms":
            norme, edition = "CXC 1-1969 ; ISO 22000:2018", f"{cf.CODEX_EDITION} ; 2018-06"
        conn.execute(
            "INSERT INTO learning_lessons (id, module_id, ordre, titre, norme, edition, clauses, "
            "source_document, source_page) VALUES (?, ?, 1, ?, ?, ?, '', ?, ?)",
            (lesson["id"], lesson["module"], lesson["titre"], norme, edition, document,
             lesson["source_page"]))
        for position, question in enumerate(lesson["questions"], start=1):
            conn.execute(
                "INSERT INTO learning_questions (lesson_id, type, enonce, options, bonnes_reponses, "
                "explication, reference, statut_verification, code) "
                "VALUES (?, 'CHOIX', ?, ?, ?, ?, ?, 'EN_ATTENTE_REVUE', ?)",
                (lesson["id"], question["q"], json.dumps(question["options"], ensure_ascii=False),
                 json.dumps([question["bonne"]]), question["explication"], question["reference"],
                 f"{lesson['id']}-q{position}"),
            )
    conn.execute("UPDATE learning_paths SET statut = 'EN_COURS' WHERE id = 'P1'")


def _iso_distractor_v10(conn: sqlite3.Connection) -> None:
    """Version 10: in lesson iso-c10-amelioration, option 8.9 (a real clause about nonconformities of products)
    was too close to the correct answer 10.1. It is replaced by 7.5. The correct answer position (1) does not
    change. Only the text of the question options changes; attempts and assessments are not touched.
    """
    import json

    old = json.dumps(["9.2", "10.1", "10.2", "8.9"], ensure_ascii=False)
    new = json.dumps(["9.2", "10.1", "10.2", "7.5"], ensure_ascii=False)
    cur = conn.execute(
        "UPDATE learning_questions SET options = ? WHERE code = 'iso-c10-amelioration-q1' AND bonnes_reponses = '[1]' "
        "AND options = ?",
        (new, old))
    if cur.rowcount == 1:
        return
    # Base neuve : la migration 8 a déjà inséré le texte corrigé depuis le contenu Python.
    already = conn.execute(
        "SELECT COUNT(*) FROM learning_questions WHERE code = 'iso-c10-amelioration-q1' "
        "AND bonnes_reponses = '[1]' AND options = ?", (new,)).fetchone()[0]
    if already != 1:
        raise RuntimeError("question iso-c10-amelioration-q1 absente ou dans un état inattendu")


@dataclass(frozen=True)
class Migration:
    version: int
    name: str
    apply: Callable[[sqlite3.Connection], None]


P4_LESSON_IDS = (
    "s4-defense-fraude", "s5-allergenes-tracabilite", "s7-fournisseurs-etiquetage",
    "s8-environnement-culture", "s9-controle-transport", "s10-croisee-verification-liberation",
    "s11-equipements-pertes-communication",
)


def _p4_fssc_v7_v11(conn: sqlite3.Connection) -> None:
    """Version 11: P4 lessons aligned on FSSC 22000 v7, section 2.5 (pages 19 to 26 of the PDF).

    Titles, questions, options, correct answers, explanations and references are taken from
    fssc/learning/content.py, as migrations 7 and 8 do. Each question keeps its code and its position, so
    the correct answer keeps its index and past attempts stay readable. Attempts and assessments are not touched.
    The lesson s6 is not part of P4 and is not changed.
    """
    import json
    from fssc.learning import content

    lessons = {lesson["id"]: lesson for lesson in content.LESSONS if lesson["id"] in P4_LESSON_IDS}
    if set(lessons) != set(P4_LESSON_IDS):
        raise RuntimeError("leçons P4 absentes du contenu")
    for lesson_id in P4_LESSON_IDS:
        lesson = lessons[lesson_id]
        cur = conn.execute("UPDATE learning_lessons SET titre = ? WHERE id = ?", (lesson["titre"], lesson_id))
        if cur.rowcount != 1:
            raise RuntimeError(f"leçon absente de la base : {lesson_id}")
        for position, question in enumerate(lesson["questions"], start=1):
            cur = conn.execute(
                "UPDATE learning_questions SET enonce = ?, options = ?, bonnes_reponses = ?, "
                "explication = ?, reference = ? WHERE code = ?",
                (question["q"], json.dumps(question["options"], ensure_ascii=False),
                 json.dumps([question["bonne"]]), question["explication"], question["reference"],
                 f"{lesson_id}-q{position}"))
            if cur.rowcount != 1:
                raise RuntimeError(f"question absente de la base : {lesson_id}-q{position}")


def _iso22002_structure_v12(conn: sqlite3.Connection) -> None:
    """Version 12: path P5 (ISO 22002-1:2025 et ISO 22002-100:2025) gets four modules (M5-1 to M5-4), one
    lesson each, and their questions. The lessons come from the French PDFs of the two standards, so they carry
    source pages, not database clauses. Path P5 moves to EN_COURS. Existing rows are not changed.
    """
    import json
    from fssc.learning import content_iso22002 as c5

    conn.executemany(
        "INSERT INTO learning_modules (id, path_id, ordre, titre) VALUES (?, 'P5', ?, ?)",
        [(mid, int(mid.split("-")[1]), titre) for mid, titre in c5.P5_MODULES])
    for lesson in c5.ISO22002_LESSONS:
        conn.execute(
            "INSERT INTO learning_lessons (id, module_id, ordre, titre, norme, edition, clauses, "
            "source_document, source_page) VALUES (?, ?, 1, ?, ?, ?, '', ?, ?)",
            (lesson["id"], lesson["module"], lesson["titre"], c5.P5_NORME, c5.P5_EDITION, c5.P5_DOCUMENT,
             lesson["source_page"]))
        for position, question in enumerate(lesson["questions"], start=1):
            conn.execute(
                "INSERT INTO learning_questions (lesson_id, type, enonce, options, bonnes_reponses, "
                "explication, reference, statut_verification, code) "
                "VALUES (?, 'CHOIX', ?, ?, ?, ?, ?, 'EN_ATTENTE_REVUE', ?)",
                (lesson["id"], question["q"], json.dumps(question["options"], ensure_ascii=False),
                 json.dumps([question["bonne"]]), question["explication"], question["reference"],
                 f"{lesson['id']}-q{position}"),
            )
    conn.execute("UPDATE learning_paths SET statut = 'EN_COURS' WHERE id = 'P5'")


def _avance_structure_v13(conn: sqlite3.Connection) -> None:
    """Version 13: path P6 (Management avancé) gets five modules (M6-2 to M6-6), one lesson each, and their
    questions. Lesson s6-actions-revue (M6-1) is not changed. Sources: ISO 22000:2018 (French PDF), so the
    lessons carry source pages, not database clauses. Existing rows are not changed.
    """
    import json
    from fssc.learning import content_avance as ca

    conn.executemany(
        "INSERT INTO learning_modules (id, path_id, ordre, titre) VALUES (?, 'P6', ?, ?)",
        [(mid, int(mid.split("-")[1]), titre) for mid, titre in ca.AVANCE_MODULES])
    for lesson in ca.AVANCE_LESSONS:
        conn.execute(
            "INSERT INTO learning_lessons (id, module_id, ordre, titre, norme, edition, clauses, "
            "source_document, source_page) VALUES (?, ?, 1, ?, ?, ?, '', ?, ?)",
            (lesson["id"], lesson["module"], lesson["titre"], ca.AVANCE_NORME, ca.AVANCE_EDITION,
             ca.AVANCE_DOCUMENT, lesson["source_page"]))
        for position, question in enumerate(lesson["questions"], start=1):
            conn.execute(
                "INSERT INTO learning_questions (lesson_id, type, enonce, options, bonnes_reponses, "
                "explication, reference, statut_verification, code) "
                "VALUES (?, 'CHOIX', ?, ?, ?, ?, ?, 'EN_ATTENTE_REVUE', ?)",
                (lesson["id"], question["q"], json.dumps(question["options"], ensure_ascii=False),
                 json.dumps([question["bonne"]]), question["explication"], question["reference"],
                 f"{lesson['id']}-q{position}"),
            )


def _audit_structure_v14(conn: sqlite3.Connection) -> None:
    """Version 14: path P7 (Compétences professionnelles en audit) gets five modules (M7-2 to M7-6), one lesson
    each, and their questions. Lesson s12-fonction-centrale-audit (M7-1) is not changed. Sources: FSSC 22000 v7
    part 3 and ISO 22000:2018 (French), so the lessons carry source pages. The simulated scenarios of M7-6 are
    fictitious and labelled as such. Existing rows are not changed.
    """
    import json
    from fssc.learning import content_audit as cu

    conn.executemany(
        "INSERT INTO learning_modules (id, path_id, ordre, titre) VALUES (?, 'P7', ?, ?)",
        [(mid, int(mid.split("-")[1]), titre) for mid, titre in cu.AUDIT_MODULES])
    for lesson in cu.AUDIT_LESSONS:
        conn.execute(
            "INSERT INTO learning_lessons (id, module_id, ordre, titre, norme, edition, clauses, "
            "source_document, source_page) VALUES (?, ?, 1, ?, ?, ?, '', ?, ?)",
            (lesson["id"], lesson["module"], lesson["titre"], cu.AUDIT_NORME, cu.AUDIT_EDITION,
             cu.AUDIT_DOCUMENT, lesson["source_page"]))
        for position, question in enumerate(lesson["questions"], start=1):
            conn.execute(
                "INSERT INTO learning_questions (lesson_id, type, enonce, options, bonnes_reponses, "
                "explication, reference, statut_verification, code) "
                "VALUES (?, 'CHOIX', ?, ?, ?, ?, ?, 'EN_ATTENTE_REVUE', ?)",
                (lesson["id"], question["q"], json.dumps(question["options"], ensure_ascii=False),
                 json.dumps([question["bonne"]]), question["explication"], question["reference"],
                 f"{lesson['id']}-q{position}"),
            )


def _s12_to_p4_v15(conn: sqlite3.Connection) -> None:
    """Version 15: lesson s12-fonction-centrale-audit (FSSC 22000 v7, 2.5.18) moves from path P7 (module M7-1)
    to path P4 (new module M4-8). Module M7-1 is then empty and is removed. Attempts, assessments and progress
    are keyed by lesson id and are not changed.
    """
    conn.execute(
        "INSERT INTO learning_modules (id, path_id, ordre, titre) VALUES "
        "('M4-8', 'P4', 8, 'Fonction centrale et audit interne (2.5.18)')")
    cur = conn.execute(
        "UPDATE learning_lessons SET module_id = 'M4-8' WHERE id = 's12-fonction-centrale-audit' AND module_id = 'M7-1'")
    if cur.rowcount != 1:
        raise RuntimeError("leçon s12-fonction-centrale-audit absente de M7-1")
    cur = conn.execute("DELETE FROM learning_modules WHERE id = 'M7-1' AND path_id = 'P7'")
    if cur.rowcount != 1:
        raise RuntimeError("module M7-1 absent ou non vide")


def _s12_reference_v16(conn: sqlite3.Connection) -> None:
    """Version 16: the references of the three questions of s12 (FSSC 22000 v7, 2.5.18) give the clause and its page
    (PDF page 26), instead of the list of clauses of the lesson.
    """
    refs = {
        "s12-fonction-centrale-audit-q1": "FSSC 22000 v7, 2.5.18.1, p. 26",
        "s12-fonction-centrale-audit-q2": "FSSC 22000 v7, 2.5.18.2, p. 26",
        "s12-fonction-centrale-audit-q3": "FSSC 22000 v7, 2.5.18.2, p. 26",
    }
    for code, ref in refs.items():
        cur = conn.execute("UPDATE learning_questions SET reference = ? WHERE code = ?", (ref, code))
        if cur.rowcount != 1:
            raise RuntimeError(f"question {code} absente")


def _references_pages_v17(conn: sqlite3.Connection) -> None:
    """Version 17: three references get their page from the referentiel table (clauses.page, title checked on that
    page): allergen traceability ISO 22000 8.3 (p. 31), CAR closure ISO 22000 10.1 (p. 46), management review
    ISO 22000 9.3 (p. 44). The reference of s9 (ISO 22000 8.7) is not changed: its clause does not match the question.
    """
    refs = {
        "s5-allergenes-tracabilite-q2": "ISO 22000:2018, 8.3, p. 31",
        "s6-actions-revue-q1": "ISO 22000:2018, 10.1, p. 46",
        "s6-actions-revue-q2": "ISO 22000:2018, 9.3, p. 44",
    }
    for code, ref in refs.items():
        cur = conn.execute("UPDATE learning_questions SET reference = ? WHERE code = ?", (ref, code))
        if cur.rowcount != 1:
            raise RuntimeError(f"question {code} absente")


def _culture_reference_v18(conn: sqlite3.Connection) -> None:
    """Version 18: question fund-culture-q2 (minimum elements of clause 2.5.8) cites FSSC 22000 v7, clause 2.5.8 a),
    page 22, instead of the guidance v6, which does not state the clause.
    """
    cur = conn.execute(
        "UPDATE learning_questions SET reference = ?, explication = ? WHERE code = 'fund-culture-q2'",
        ("FSSC 22000 v7, 2.5.8 a), p. 22",
         "La clause 2.5.8 a) de la version 7 (p. 22) liste ces quatre éléments."))
    if cur.rowcount != 1:
        raise RuntimeError("question fund-culture-q2 absente")


def _nonconformity_reference_v19(conn: sqlite3.Connection) -> None:
    """Version 19: question s9-controle-transport-q3 (non-conforming product) cites ISO 22000:2018, 8.9
    (« Maîtrise des non-conformités des produits et des processus », p. 40), not 8.7 (monitoring and measurement).
    """
    cur = conn.execute(
        "UPDATE learning_questions SET reference = ?, explication = ? WHERE code = 's9-controle-transport-q3'",
        ("ISO 22000:2018, 8.9, p. 40",
         "Il doit être identifié et isolé pour éviter sa sortie ou son utilisation. Ce point relève de la maîtrise "
         "des non-conformités d'ISO 22000:2018, 8.9, hors texte de la v7."))
    if cur.rowcount != 1:
        raise RuntimeError("question s9-controle-transport-q3 absente")


def _prp_frequency_option_v20(conn: sqlite3.Connection) -> None:
    """Version 20: the correct option of s10-croisee-verification-liberation-q2 no longer says « au moins
    mensuellement » : clause 2.5.12 gives monthly checks as an example (« routine (e.g., monthly) »), with a
    frequency based on risk.
    """
    import json

    old = "Réalisées au moins mensuellement, avec une fréquence et des critères fondés sur le risque"
    new = "Routinières (par exemple mensuelles), avec une fréquence et des critères fondés sur le risque"
    row = conn.execute(
        "SELECT options FROM learning_questions WHERE code = 's10-croisee-verification-liberation-q2'").fetchone()
    if row is None:
        raise RuntimeError("question s10-croisee-verification-liberation-q2 absente")
    options = json.loads(row[0])
    if options[0] == new:
        return  # base créée avec le contenu courant : déjà à jour
    if options[0] != old:
        raise RuntimeError("option de référence inattendue pour s10-croisee-verification-liberation-q2")
    options[0] = new
    conn.execute(
        "UPDATE learning_questions SET options = ? WHERE code = 's10-croisee-verification-liberation-q2'",
        (json.dumps(options, ensure_ascii=False),))


def _audit_scenario_v21(conn: sqlite3.Connection) -> None:
    """Version 21: question audit-scenarios-simules-q1 (P7, M7-6) is stated for a surveillance audit. Without that
    precision, the answer « suspension » was wrong for an initial audit, where clause 6.2.2 (p. 43) requires the
    Stage 2 audit to be repeated within 6 months.
    """
    cur = conn.execute(
        "UPDATE learning_questions SET enonce = ?, options = ?, explication = ?, reference = ? "
        "WHERE code = 'audit-scenarios-simules-q1'",
        ("[SIMULÉ, fictif] Lors d'un audit de surveillance, une non-conformité majeure n'est pas clôturée 30 jours "
         "après la fin de l'audit, sans mesure temporaire acceptée. Selon 6.2.2 :",
         '["Le certificat est suspendu", "Rien : 30 jours est acceptable", "Un avertissement oral suffit", '
         '"La non-conformité devient mineure après 30 jours"]',
         "6.2.2 3) : sans clôture dans les 28 jours, le certificat est suspendu (p. 43). Pour un audit initial, la règle "
         "est différente : le Stage 2 est à refaire dans les 6 mois (même page).",
         "FSSC 22000 v7, partie 3, 6.2.2 3), p. 43"))
    if cur.rowcount != 1:
        raise RuntimeError("question audit-scenarios-simules-q1 absente")


def _analysis_pages_v22(conn: sqlite3.Connection) -> None:
    """Version 22: the lesson adv-analyse-risques-sms (P6) cites the sub-clauses 8.5.2.2 to 8.5.2.4 at their exact
    pages, 35 and 36 of the French ISO 22000:2018 PDF, instead of the broad range 32 to 39.
    """
    cur = conn.execute(
        "UPDATE learning_lessons SET source_page = ? WHERE id = 'adv-analyse-risques-sms'",
        ("ISO 22000:2018, 6.1 (p. 24) ; 8.5.2.2 à 8.5.2.4 (p. 35 à 36)",))
    if cur.rowcount != 1:
        raise RuntimeError("leçon adv-analyse-risques-sms absente")
    for code, ref in (("adv-analyse-risques-sms-q2", "ISO 22000:2018, 8.5.2.2 à 8.5.2.4, p. 35 à 36"),
                      ("adv-analyse-risques-sms-q3", "ISO 22000:2018, 8.5.2.3, p. 36")):
        cur = conn.execute("UPDATE learning_questions SET reference = ? WHERE code = ?", (ref, code))
        if cur.rowcount != 1:
            raise RuntimeError(f"question {code} absente")


def _iso22002_english_v23(conn: sqlite3.Connection) -> None:
    """Version 23: the P5 lessons (ISO 22002-1 and ISO 22002-100) cite the official English texts, with the pages of
    those PDFs. The French PDFs in the project folder carry « Machine Translated by Google » on every page and are
    not used as sources. Clauses that ISO 22002-1 only refers to ISO 22002-100 are now cited at their requirement in
    ISO 22002-100. The content comes from fssc.learning.content_iso22002.
    """
    import json
    from fssc.learning import content_iso22002 as ci

    for lesson in ci.ISO22002_LESSONS:
        cur = conn.execute(
            "UPDATE learning_lessons SET norme = ?, edition = ?, source_document = ?, source_page = ? WHERE id = ?",
            (ci.P5_NORME, ci.P5_EDITION, ci.P5_DOCUMENT, lesson["source_page"], lesson["id"]))
        if cur.rowcount != 1:
            raise RuntimeError(f"leçon {lesson['id']} absente")
        for position, question in enumerate(lesson["questions"], start=1):
            cur = conn.execute(
                "UPDATE learning_questions SET enonce = ?, options = ?, bonnes_reponses = ?, explication = ?, "
                "reference = ? WHERE code = ?",
                (question["q"], json.dumps(question["options"], ensure_ascii=False),
                 json.dumps([question["bonne"]]), question["explication"], question["reference"],
                 f"{lesson['id']}-q{position}"))
            if cur.rowcount != 1:
                raise RuntimeError(f"question {lesson['id']}-q{position} absente")


MIGRATIONS: List[Migration] = [
    Migration(1, "audit_log et second_confirme_le", _baseline_v1),
    Migration(2, "requirement_meta (métadonnées des exigences)", _requirement_meta_v2),
    Migration(3, "documents gérés, révisions figées, liens exigence-document", _documents_v3),
    Migration(4, "progression de formation et historique des évaluations", _learning_v4),
    Migration(5, "académie : parcours, modules, leçons, questions, tentatives", _academy_v5),
    Migration(6, "académie : sept leçons ISO 22000 (chapitres 4 à 10)", _academy_seed_v6),
    Migration(7, "académie : banque de questions avec codes stables", _question_bank_v7),
    Migration(8, "académie : parcours P2 (maîtrise HACCP), dix modules CXC 1-1969", _haccp_structure_v8),
    Migration(9, "académie : parcours P1 (fondamentaux), sept modules", _fundamentals_v9),
    Migration(10, "académie : correction d'un distracteur ISO 22000 (chapitre 10)", _iso_distractor_v10),
    Migration(11, "académie : parcours P4 aligné sur FSSC 22000 v7, section 2.5", _p4_fssc_v7_v11),
    Migration(12, "académie : parcours P5 (ISO 22002-1 et ISO 22002-100), modules et questions", _iso22002_structure_v12),
    Migration(13, "académie : parcours P6 (management avancé), modules et questions", _avance_structure_v13),
    Migration(14, "académie : parcours P7 (audit), modules et questions", _audit_structure_v14),
    Migration(15, "académie : s12 (2.5.18, fonction centrale) rattachée au parcours P4", _s12_to_p4_v15),
    Migration(16, "académie : références de s12 avec clause et page (FSSC 22000 v7, p. 26)", _s12_reference_v16),
    Migration(17, "académie : références avec page (ISO 22000 8.3, 9.3, 10.1)", _references_pages_v17),
    Migration(18, "académie : référence de la question sur la clause 2.5.8 (FSSC v7, p. 22)", _culture_reference_v18),
    Migration(19, "académie : question sur les produits non conformes (ISO 22000 8.9, p. 40)", _nonconformity_reference_v19),
    Migration(20, "académie : formulation de la vérification des PRP (2.5.12, fréquence fondée sur le risque)", _prp_frequency_option_v20),
    Migration(21, "académie : scénario P7 précisé (audit de surveillance, 6.2.2)", _audit_scenario_v21),
    Migration(22, "académie : pages exactes de 8.5.2.2 à 8.5.2.4 dans P6 (p. 35 et 36)", _analysis_pages_v22),
    Migration(23, "académie : P5 fondé sur les textes anglais officiels (pages EN, renvois vers ISO 22002-100)", _iso22002_english_v23),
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
