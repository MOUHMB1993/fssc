"""Automatic proposal of one evidence link per requirement.

A proposal is NOT evidence. It is stored with statut 'propose' and must be confirmed by the user.
Generic training decks and audit reports are excluded, because they do not prove that a factory
practice exists. Requirements with no specific candidate are reported as gaps.
"""

import csv
import sqlite3
from pathlib import Path
from typing import List, Optional, Tuple

from fssc.gap.analysis import _search_documents
from fssc.gap.hints import hints_for

PROJECT = Path(__file__).resolve().parents[2]
REPORT = PROJECT / "reports" / "liens_proposes_2026-12-03.csv"

# Documents that exist in the folder but do not prove a specific practice.
EXCLUDED_MARKERS = (
    "QC_SOBCO",             # generic training deck
    "sensibilisation et formation",
    "Other Stages Report",  # certification audit report
    "Full  Report", "Full Report",
    "Guide OMS",            # WHO reference guide
    "CXP_",                 # Codex text
    "Contrat",              # supplier contract
    "Exemple sur les formation",
)
MIN_TERMS = 1


def _excluded(rel_path: str) -> bool:
    return any(marker in rel_path for marker in EXCLUDED_MARKERS)


def pick_candidate(conn: sqlite3.Connection, numero: str, titre: str) -> Optional[Tuple[str, str, List[str]]]:
    """Best specific internal document for a requirement: (rel_path, location, matched terms)."""
    terms = hints_for(numero, titre)
    if not terms:
        return None
    for rel, _passages, loc, matched in _search_documents(conn, terms):
        if _excluded(rel):
            continue
        if len(matched) >= MIN_TERMS:
            return rel, loc, matched
    return None


def propose_all(conn: sqlite3.Connection) -> dict:
    """Store one 'propose' link per requirement that has no link yet. Returns counts and rows."""
    clauses = conn.execute(
        "SELECT referentiel, numero, titre FROM clauses ORDER BY referentiel, rowid"
    ).fetchall()
    proposed, none_found = [], []
    for referentiel, numero, titre in clauses:
        existing = conn.execute(
            "SELECT COUNT(*) FROM evidence_links WHERE referentiel=? AND numero=? AND statut IN ('propose','confirme')",
            (referentiel, numero),
        ).fetchone()[0]
        if existing:
            continue
        candidate = pick_candidate(conn, numero, titre)
        if candidate is None:
            none_found.append((referentiel, numero, titre))
            continue
        rel, loc, matched = candidate
        note = "Candidat automatique (termes : " + ", ".join(matched) + "). À vérifier avant confirmation."
        conn.execute(
            """INSERT INTO evidence_links (referentiel, numero, rel_path, location, statut, note)
               VALUES (?, ?, ?, ?, 'propose', ?)""",
            (referentiel, numero, rel, loc, note),
        )
        proposed.append((referentiel, numero, titre, rel, loc, ", ".join(matched)))
    conn.commit()
    return {"proposed": proposed, "none_found": none_found}


def write_report(result: dict, path: Path = REPORT) -> None:
    with open(path, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["statut", "référentiel", "numéro", "titre", "document proposé", "emplacement", "termes"])
        for ref, num, tit, rel, loc, terms in result["proposed"]:
            w.writerow(["à vérifier", ref, num, tit, rel, loc, terms])
        for ref, num, tit in result["none_found"]:
            w.writerow(["aucun document spécifique (lacune probable)", ref, num, tit, "", "", ""])
