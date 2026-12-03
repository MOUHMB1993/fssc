"""Gap analysis: for each requirement, search the index for internal documents that may prove it.

The result is an automatic PROPOSAL. A match is not evidence until the user confirms it.
Requirement texts are never generated; they come from the clauses table.
"""

import csv
import re
import sqlite3
from pathlib import Path
from typing import Dict, List

from fssc.gap.hints import HINTS, hints_for, is_internal, match_expression

PROJECT = Path(__file__).resolve().parents[2]
REPORT = PROJECT / "reports" / "analyse_ecarts_2026-12-03.csv"

STOPWORDS = {
    "dans", "pour", "avec", "sont", "entre", "leur", "leurs", "afin", "cette", "cela",
    "être", "sans", "aux", "des", "les", "une", "son", "ses", "par", "sur",
    "que", "qui", "est", "pas", "plus", "ainsi", "tout", "tous", "toute", "comme",
    "système", "management",
    "shall", "that", "this", "with", "from", "into", "their", "which", "all", "food",
    "chain", "categories", "category", "organization", "system", "requirements",
    "ensure", "where", "and", "the", "for", "are", "any", "can", "per",
}


def keywords(title: str, limit: int = 3) -> List[str]:
    """Most specific words of a requirement title (longest first, no stopwords)."""
    words = re.findall(r"[A-Za-zÀ-ÿ]{4,}", title.lower().replace("’", "'"))
    seen, picked = set(), []
    for w in words:
        w = w.replace("'", "")
        if w in STOPWORDS or w in seen or len(w) < 4:
            continue
        seen.add(w)
        picked.append(w)
    picked.sort(key=len, reverse=True)
    return picked[:limit]


def classify(hit_count: int) -> str:
    if hit_count == 0:
        return "Lacune probable"
    return "Candidats à examiner"


def reliability(words: List[str]) -> str:
    """One generic keyword gives many unrelated matches; say so instead of hiding it."""
    if not words:
        return "nulle (titre sans mot-clé)"
    if len(words) == 1:
        return "faible (un seul mot)"
    return "moyenne"


def _search_documents(conn: sqlite3.Connection, terms: List[str]) -> List[tuple]:
    """Internal documents matching any term, ranked by number of matching passages.

    Returns [(rel_path, passages_matched, first_location), ...] (best first).
    """
    if not terms:
        return []
    # One query per term: a document is ranked by how many DIFFERENT terms it contains,
    # then by passages. This stops very long spreadsheets from winning on volume alone.
    per_doc: Dict[str, dict] = {}
    for term in terms:
        rows = conn.execute(
            """SELECT rel_path, location FROM passages
               WHERE passages MATCH ? ORDER BY bm25(passages) LIMIT 1000""",
            (match_expression([term]),),
        ).fetchall()
        for rel_path, location in rows:
            if not is_internal(rel_path):
                continue
            entry = per_doc.setdefault(rel_path, {"terms": set(), "passages": 0, "loc": location})
            entry["terms"].add(term)
            entry["passages"] += 1
    ranked = sorted(
        per_doc.items(),
        key=lambda kv: (len(kv[1]["terms"]), kv[1]["passages"]),
        reverse=True,
    )
    return [(rel, e["passages"], e["loc"], sorted(e["terms"])) for rel, e in ranked]


def analyse(conn: sqlite3.Connection) -> List[dict]:
    clauses = conn.execute(
        "SELECT referentiel, numero, titre FROM clauses ORDER BY referentiel, rowid"
    ).fetchall()
    titles = {numero: titre for _, numero, titre in clauses}
    rows = []
    for referentiel, numero, titre in clauses:
        terms = hints_for(numero, titre)
        if numero not in HINTS and "." in numero and not keywords(titre):
            # e.g. "REQUIREMENTS": use the parent clause title instead
            parent = numero.rsplit(".", 1)[0]
            terms = hints_for(parent, titles.get(parent, ""))
        found = _search_documents(conn, terms)
        curated = numero in HINTS
        status = classify(len(found))
        if not terms:
            status = "Non évaluable automatiquement (titre sans mot-clé)"
        rows.append({
            "referentiel": referentiel,
            "numero": numero,
            "titre": titre,
            "mots_cles": ", ".join(terms),
            "nb_documents": len(found),
            "meilleurs_documents": " | ".join(
                f"{rel} ({len(t)} termes : {', '.join(t)}; {loc})" for rel, _, loc, t in found[:3]
            ),
            "fiabilite": "moyenne (mots-clés révisables)" if curated else "faible (mots du titre)",
            "statut_propose": status,
            "statut_validation": "à valider",
        })
    return rows


def write_report(rows: List[dict], path: Path = REPORT) -> None:
    with open(path, "w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.writer(fh, delimiter=";")
        writer.writerow(["référentiel", "numéro", "titre", "termes recherchés",
                         "nb documents trouvés", "meilleurs documents (passages, emplacement)",
                         "fiabilité de la recherche", "statut proposé", "validation"])
        for r in rows:
            writer.writerow([r["referentiel"], r["numero"], r["titre"], r["mots_cles"],
                             r["nb_documents"], r["meilleurs_documents"], r["fiabilite"],
                             r["statut_propose"], r["statut_validation"]])
