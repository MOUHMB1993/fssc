"""Build the requirement table from the official text (read-only), status 'à valider'.

Sources:
- ISO 22000:2018 (FR), body pages 12 to 47 (page 12 = clause 1, page 48 = Annexe A).
- FSSC 22000 Version 7.0 (EN, official), section 2.5 Additional Requirements, pages 18 to 27.
"""

import csv
import sqlite3
from pathlib import Path

from fssc.clauses.parser import find_clauses, locate_bodies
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


def build() -> dict:
    conn = sqlite3.connect(str(DB_PATH))
    init_db(conn)
    conn.executescript(CREATE)
    conn.execute("DELETE FROM clauses")

    iso = _extract(_pages(conn, ISO_FILE, ISO_PAGES), "ISO 22000:2018", ISO_FILE, _iso_items(conn))
    v7 = _extract(_pages(conn, V7_FILE, V7_PAGES), "FSSC 22000 v7 — 2.5", V7_FILE, _v7_items(conn))

    for row in iso + v7:
        conn.execute(
            "INSERT INTO clauses (referentiel, numero, titre, extrait, source, page) "
            "VALUES (:referentiel, :numero, :titre, :extrait, :source, :page)",
            row,
        )
    conn.commit()

    REVIEW_CSV.parent.mkdir(parents=True, exist_ok=True)
    with open(REVIEW_CSV, "w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.writer(fh, delimiter=";")
        writer.writerow(["référentiel", "numéro", "titre", "extrait (texte officiel)",
                         "source", "page PDF", "statut"])
        for row in iso + v7:
            writer.writerow([row["referentiel"], row["numero"], row["titre"], row["extrait"],
                             row["source"], row["page"], "à valider"])
    conn.close()
    return {"iso_22000": len(iso), "fssc_v7_2_5": len(v7)}


if __name__ == "__main__":
    print(build())
