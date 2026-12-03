"""Build the requirement table from the official text (read-only), status 'à valider'.

Sources:
- ISO 22000:2018 (FR), body pages 12 to 47 (page 12 = clause 1, page 48 = Annexe A).
- FSSC 22000 Version 7.0 (EN, official), section 2.5 Additional Requirements, pages 18 to 27.
"""

import csv
import re
import sqlite3
from pathlib import Path

from fssc.clauses.parser import find_clauses, locate_bodies
from fssc.core import migrations
from fssc.index.store import init_db

PROJECT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT / "data" / "fssc.db"
REVIEW_CSV = PROJECT / "reports" / "exigences_a_valider_2026-12-03.csv"

ISO_FILE = "2 docuemnt audite et reference FSSC22000\\FSSC22000 -2025\\ISO 22000 v 2018 Fr.pdf"
ISO_PAGES = range(12, 48)
V7_FILE = "FSSC-22000-Scheme-Version-7.pdf"
V7_PAGES = range(18, 28)

CREATE = """
CREATE TABLE IF NOT EXISTS clauses (
    referentiel TEXT,
    numero TEXT,
    titre TEXT,
    extrait TEXT,
    source TEXT,
    page INTEGER,
    statut TEXT DEFAULT 'à valider',
    PRIMARY KEY (referentiel, numero)
);
"""


def _pages(conn, rel_path, page_range):
    rows = conn.execute(
        "SELECT location, text FROM passages WHERE rel_path = ? ORDER BY rowid", (rel_path,)
    ).fetchall()
    selected = []
    for location, text in rows:
        number = int(location.split()[-1]) if location.startswith("page ") else -1
        if number in page_range:
            selected.append((number, text))
    return selected


def _lines(pages):
    """(page, line) for every line of the given (page, text) pairs."""
    return [(n, line) for n, text in pages for line in text.splitlines()]


def _iso_items(conn):
    """Numbered clause list from the official Annex B table of ISO 22000 (page 50)."""
    annex = _pages(conn, ISO_FILE, range(50, 53))  # Annexe B spans pages 50 to 52
    items, seen = [], set()
    for clause in find_clauses("\n".join(text for _, text in annex)):
        head = clause.number.split(".")[0]
        if head in {"4", "5", "6", "7", "8", "9", "10"} and clause.number not in seen:
            seen.add(clause.number)
            items.append((clause.number, clause.title))
    return items


def _extract(pages, referentiel, source, items):
    """items: (number, title) in order. Body text is located by title in the given pages."""
    located = locate_bodies(_lines(pages), items)
    rows = []
    for number, title in items:
        if number not in located:
            continue
        page, body = located[number]
        rows.append({
            "referentiel": referentiel,
            "numero": number,
            "titre": title,
            "extrait": body,
            "source": source,
            "page": page,
        })
    return rows


def _v7_items(conn):
    """Numbered requirements of section 2.5 of FSSC v7, found from the heading layout."""
    pages = _pages(conn, V7_FILE, V7_PAGES)
    full = "\n".join(text for _, text in pages)
    seen, items = set(), []
    for clause in find_clauses(full):
        if clause.number.startswith("2.5") and clause.number not in seen:
            seen.add(clause.number)
            items.append((clause.number, clause.title))
    return items


# ISO 22002 (English official text of the 2025 editions, the only readable complete version).
ISO22002_1_FILE = "2 docuemnt audite et reference FSSC22000\\FSSC22000 -2025\\ISOTS 22002 2025\\1-iso_22002-1_2025en.pdf"
ISO22002_100_FILE = "2 docuemnt audite et reference FSSC22000\\FSSC22000 -2025\\ISOTS 22002 2025\\4-iso_22002-100_2025en.pdf"
ISO22002_1_REF = "ISO 22002-1:2025"
ISO22002_100_REF = "ISO 22002-100:2025"
ISO22002_EDITION = "{ref}, première édition 2025-07 (texte anglais officiel)"

# Footer lines printed on every page of ISO documents; they are not requirement text.
_FOOTER = re.compile(r"ISO\s*2025|All rights reserved")
MIN_BODY_CHARS = 60  # an entry needs at least this much requirement text


def _without_footers(text: str) -> str:
    return "\n".join(line for line in text.splitlines() if not _FOOTER.search(line))


# Contents lines carry dot leaders and a page number; "Scope", "Normative references" and the
# terms and definitions (clause 3) are not requirements.
_DOT_LEADER = re.compile(r"\.{4,}|\s\d+$")
_NOT_A_REQUIREMENT = re.compile(r"^(1|2|3(\.\d+)*)$")


# ISO 22002-1 often states only that the Part 100 requirements apply: the clause exists, its
# requirements are in ISO 22002-100. Such clauses are kept and categorised as references.
_REFERENCE_ONLY = re.compile(r"^The requirements in ISO 22002-100( and the following)? shall apply\.?( \d{1,2})?$")
REFERENCE_CATEGORY = "renvoi vers ISO 22002-100"
REQUIREMENT_CATEGORY = "exigence officielle"


def _is_reference(body: str) -> bool:
    return bool(_REFERENCE_ONLY.match(body.strip()))


def iso22002_items(text: str):
    """(number, title) of the clause entries that have requirement text, in document order.

    The contents list repeats every number; only the last occurrence (the body) is kept.
    """
    candidates = [
        c for c in find_clauses(_without_footers(text))
        if (len(c.body) >= MIN_BODY_CHARS or _is_reference(c.body))
        and not _DOT_LEADER.search(c.title)
        and not _NOT_A_REQUIREMENT.match(c.number)
    ]
    last = {c.number: c for c in candidates}
    return [(c.number, c.title) for c in candidates if last[c.number] is c]


def iso22002_rows(pages, referentiel: str, source: str):
    """Rows for `clauses` from (page, text) pairs of an ISO 22002 file."""
    clean = [(number, _without_footers(text)) for number, text in pages]
    text = "\n".join(t for _, t in clean)
    rows = _extract(clean, referentiel, source, iso22002_items(text))
    for row in rows:
        row["categorie"] = REFERENCE_CATEGORY if _is_reference(row["extrait"]) else REQUIREMENT_CATEGORY
    return rows


def _meta(referentiel: str):
    """(edition, langue) of a referentiel, as stated on its cover page."""
    if referentiel.startswith("ISO 22000"):
        return "ISO 22000:2018, deuxième édition 2018-06", "fr"
    if referentiel.startswith("FSSC 22000 v7"):
        return "FSSC 22000 Version 7.0, mai 2026", "en"
    if referentiel == ISO22002_1_REF:
        return ISO22002_EDITION.format(ref=ISO22002_1_REF), "en"
    if referentiel == ISO22002_100_REF:
        return ISO22002_EDITION.format(ref=ISO22002_100_REF), "en"
    raise ValueError(f"référentiel inconnu : {referentiel}")


def build() -> dict:
    conn = sqlite3.connect(str(DB_PATH))
    init_db(conn)
    if migrations.pending(conn):
        conn.close()
        raise RuntimeError("Migrations en attente : lancer d'abord `python -m fssc.core migrate`.")
    conn.executescript(CREATE)
    conn.execute("DELETE FROM clauses")
    conn.execute("DELETE FROM requirement_meta")

    iso = _extract(_pages(conn, ISO_FILE, ISO_PAGES), "ISO 22000:2018", ISO_FILE, _iso_items(conn))
    v7 = _extract(_pages(conn, V7_FILE, V7_PAGES), "FSSC 22000 v7 — 2.5", V7_FILE, _v7_items(conn))
    iso22002_1 = iso22002_rows(_pages(conn, ISO22002_1_FILE, range(1, 1000)), ISO22002_1_REF, ISO22002_1_FILE)
    # ISO 22002 texts are read from the same passages table (no re-extraction of the PDFs).
    iso22002_100 = iso22002_rows(_pages(conn, ISO22002_100_FILE, range(1, 1000)), ISO22002_100_REF, ISO22002_100_FILE)
    rows = iso + v7 + iso22002_1 + iso22002_100

    for row in rows:
        conn.execute(
            "INSERT INTO clauses (referentiel, numero, titre, extrait, source, page) "
            "VALUES (:referentiel, :numero, :titre, :extrait, :source, :page)",
            row,
        )
        edition, langue = _meta(row["referentiel"])
        conn.execute(
            "INSERT INTO requirement_meta (referentiel, numero, edition, langue, categorie, applicabilite, verification) "
            "VALUES (?, ?, ?, ?, ?, 'à vérifier', 'à valider')",
            (row["referentiel"], row["numero"], edition, langue, row.get("categorie", REQUIREMENT_CATEGORY)),
        )
    conn.commit()

    REVIEW_CSV.parent.mkdir(parents=True, exist_ok=True)
    with open(REVIEW_CSV, "w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.writer(fh, delimiter=";")
        writer.writerow(["référentiel", "numéro", "titre", "extrait (texte officiel)",
                         "source", "page PDF", "statut"])
        for row in rows:
            writer.writerow([row["referentiel"], row["numero"], row["titre"], row["extrait"],
                             row["source"], row["page"], "à valider"])
    conn.close()
    return {"iso_22000": len(iso), "fssc_v7_2_5": len(v7),
            "iso_22002_1_2025": len(iso22002_1), "iso_22002_100_2025": len(iso22002_100)}


if __name__ == "__main__":
    print(build())
