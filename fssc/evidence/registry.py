"""Evidence register and CAR register (SQLite tables), and the gap list built from them.

Rules:
- A link between a requirement and a document is only PROPOSED by search. It becomes evidence
  only when the user CONFIRMS it, with the date written in the document.
- A CAR is closed only when its status is CLOS_CONFIRME. Anything else counts as open.
- Nothing is written to the source folder. Only the index database is changed.
"""

import csv
import sqlite3
from datetime import date, datetime
from pathlib import Path
from typing import Dict, List, Optional

from fssc.core import audit

SCHEMA = """
CREATE TABLE IF NOT EXISTS findings (
    id INTEGER PRIMARY KEY,
    annee INTEGER NOT NULL,
    referentiel TEXT,
    clause TEXT,
    constat TEXT NOT NULL,
    gravite TEXT,
    source TEXT,
    remarque TEXT,
    statut TEXT NOT NULL DEFAULT 'OUVERT',
    UNIQUE (annee, clause, constat)
);
CREATE TABLE IF NOT EXISTS evidence_links (
    id INTEGER PRIMARY KEY,
    referentiel TEXT NOT NULL,
    numero TEXT NOT NULL,
    rel_path TEXT NOT NULL,
    location TEXT,
    statut TEXT NOT NULL CHECK (statut IN ('propose', 'confirme', 'rejete')),
    date_preuve TEXT,
    source_date TEXT,
    confirme_le TEXT,
    note TEXT
);
"""

CLOS_CONFIRME = "CLOS CONFIRMÉ"
DEFAULT_MAX_AGE_DAYS = 365


def init_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA)
    columns = {row[1] for row in conn.execute("PRAGMA table_info(evidence_links)")}
    if "second_confirme_le" not in columns:
        conn.execute("ALTER TABLE evidence_links ADD COLUMN second_confirme_le TEXT")
        conn.commit()


def import_findings(conn: sqlite3.Connection, csv_path: Path) -> int:
    """Load or refresh CAR rows from the review CSV (semicolon, UTF-8 with BOM).

    Rows are matched on (year, clause, finding). Status is refreshed from the file.
    """
    count = 0
    with open(csv_path, encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh, delimiter=";"):
            conn.execute(
                """INSERT INTO findings (annee, referentiel, clause, constat, gravite, source, remarque, statut)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                   ON CONFLICT(annee, clause, constat) DO UPDATE SET
                     referentiel=excluded.referentiel, gravite=excluded.gravite,
                     source=excluded.source, remarque=excluded.remarque, statut=excluded.statut""",
                (int(r["année audit"]), r["référentiel"], r["clause"], r["constat"],
                 r["gravité"], r["source"], r["clôture / remarque"], r["statut"]),
            )
            count += 1
    conn.commit()
    return count


def propose_link(conn: sqlite3.Connection, referentiel: str, numero: str, rel_path: str,
                 location: str = "", note: str = "") -> int:
    cur = conn.execute(
        """INSERT INTO evidence_links (referentiel, numero, rel_path, location, statut, note)
           VALUES (?, ?, ?, ?, 'propose', ?)""",
        (referentiel, numero, rel_path, location, note),
    )
    conn.commit()
    return cur.lastrowid


def confirm_link(conn: sqlite3.Connection, link_id: int, date_preuve: str,
                 source_date: str, note: str = "") -> None:
    """Confirm a proposed link. date_preuve is the date written in the document (YYYY-MM-DD).

    source_date says where the date comes from: 'document', 'nom' (file name) or 'modification'
    (file modification date, fallback only, not confirmed).
    """
    datetime.strptime(date_preuve, "%Y-%m-%d")  # rejects malformed dates
    if source_date not in ("document", "nom", "modification"):
        raise ValueError("source_date doit être 'document', 'nom' ou 'modification'")
    conn.execute(
        """UPDATE evidence_links SET statut='confirme', date_preuve=?, source_date=?,
               confirme_le=?, second_confirme_le=NULL, note=COALESCE(NULLIF(?, ''), note) WHERE id=?""",
        (date_preuve, source_date, datetime.now().isoformat(timespec="seconds"), note, link_id),
    )
    audit.log_action(conn, "confirmer", "evidence_links", link_id,
                     f"date écrite {date_preuve} ({source_date})")
    conn.commit()


def second_confirm(conn: sqlite3.Connection, link_id: int) -> None:
    """Second confirmation of an already confirmed link (second look at the same document)."""
    cur = conn.execute(
        """UPDATE evidence_links SET second_confirme_le=?
           WHERE id=? AND statut='confirme'""",
        (datetime.now().isoformat(timespec="seconds"), link_id),
    )
    if cur.rowcount != 1:
        raise ValueError("Seule une preuve déjà confirmée peut recevoir une seconde confirmation.")
    audit.log_action(conn, "seconde confirmation", "evidence_links", link_id)
    conn.commit()


def pending_second_confirmation(conn: sqlite3.Connection) -> List[Dict]:
    rows = conn.execute(
        """SELECT id, referentiel, numero, rel_path, location, date_preuve FROM evidence_links
           WHERE statut='confirme' AND second_confirme_le IS NULL ORDER BY id"""
    ).fetchall()
    return [{"id": i, "referentiel": r, "numero": n, "rel_path": p, "location": l, "date_preuve": d}
            for i, r, n, p, l, d in rows]


def reject_link(conn: sqlite3.Connection, link_id: int, note: str = "") -> None:
    conn.execute("UPDATE evidence_links SET statut='rejete', note=? WHERE id=?", (note, link_id))
    audit.log_action(conn, "rejeter", "evidence_links", link_id, note)
    conn.commit()


def open_findings(conn: sqlite3.Connection) -> List[Dict]:
    rows = conn.execute(
        """SELECT annee, clause, constat, statut FROM findings
           WHERE statut IS NULL OR statut != ? ORDER BY annee, clause""",
        (CLOS_CONFIRME,),
    ).fetchall()
    return [{"annee": a, "clause": c, "constat": k, "statut": s} for a, c, k, s in rows]


# Decision (2026-12-04): ISO 9001:2015 is not a requirement of FSSC 22000 v7. It stays in the register as a
# reference, out of the gap calculation, the dashboard counts and the readiness checklist. ISO 22002-1 and
# ISO 22002-100 are PRP requirements for the CIV subcategory (FSSC v7, table 1): they now count in the gaps.
# Remove an entry here to bring it back.
EXCLUDED_FROM_GAPS = ("ISO 9001:2015",)


# Decision (2026-12-04): an ISO 22002-1 clause whose whole text only says that the ISO 22002-100 requirements
# apply is a pointer, not a requirement of its own: the requirement is proved through ISO 22002-100. Clauses
# that add their own text ("... and the following shall apply") stay in the gaps.
_POINTER_TO_22002_100 = (
    "referentiel = 'ISO 22002-1:2025' AND trim(coalesce(extrait, '')) LIKE 'The requirements in ISO 22002-100 shall apply.%' "
    "AND trim(coalesce(extrait, '')) NOT LIKE '%and the following%'"
)


def gap_clauses(conn: sqlite3.Connection) -> list:
    """(referentiel, numero, titre) of the requirements used for gaps, in register order."""
    placeholders = ",".join("?" * len(EXCLUDED_FROM_GAPS))
    columns = {row[1] for row in conn.execute("PRAGMA table_info(clauses)")}
    pointer = f" AND NOT ({_POINTER_TO_22002_100})" if "extrait" in columns else ""
    return conn.execute(
        f"SELECT referentiel, numero, titre FROM clauses WHERE referentiel NOT IN ({placeholders}){pointer} "
        "ORDER BY referentiel, rowid",
        EXCLUDED_FROM_GAPS,
    ).fetchall()


def chapter_clauses(conn: sqlite3.Connection) -> set:
    """Chapter headings: clauses that have sub-requirements and no link of their own
    (e.g. 8 when 8.1 ... 8.9 exist). They are not requirements to prove."""
    clauses = [(r, n) for r, n, _ in gap_clauses(conn)]
    chapters = set()
    for referentiel, numero in clauses:
        if not any(r == referentiel and n.startswith(numero + ".") for r, n in clauses):
            continue
        linked = conn.execute(
            """SELECT COUNT(*) FROM evidence_links WHERE referentiel=? AND numero=?
               AND statut IN ('confirme', 'propose')""",
            (referentiel, numero),
        ).fetchone()[0]
        if not linked:
            chapters.add((referentiel, numero))
    return chapters


def gaps(conn: sqlite3.Connection, today: Optional[date] = None,
         max_age_days: int = DEFAULT_MAX_AGE_DAYS) -> Dict[str, List[Dict]]:
    """Gap list: requirements without a confirmed link, confirmed evidence older than the limit,
    and CAR not confirmed as closed. Chapter headings are not requirements and are skipped."""
    today = today or date.today()
    sans_preuve, preuve_ancienne = [], []
    chapters = chapter_clauses(conn)
    clauses = gap_clauses(conn)
    for referentiel, numero, titre in clauses:
        if (referentiel, numero) in chapters:
            continue
        links = conn.execute(
            """SELECT rel_path, date_preuve FROM evidence_links
               WHERE referentiel=? AND numero=? AND statut='confirme'""",
            (referentiel, numero),
        ).fetchall()
        if not links:
            sans_preuve.append({"referentiel": referentiel, "numero": numero, "titre": titre})
            continue
        if all(_too_old(d, today, max_age_days) for _, d in links):
            preuve_ancienne.append({"referentiel": referentiel, "numero": numero, "titre": titre,
                                    "dates": ", ".join(sorted(d or "?" for _, d in links))})
    return {
        "sans_preuve": sans_preuve,
        "preuve_ancienne": preuve_ancienne,
        "car_ouvertes": open_findings(conn),
    }


def _too_old(date_text: Optional[str], today: date, max_age_days: int) -> bool:
    if not date_text:
        return True
    try:
        d = datetime.strptime(date_text, "%Y-%m-%d").date()
    except ValueError:
        return True
    return (today - d).days > max_age_days
