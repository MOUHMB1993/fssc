"""Export du classement FSSC 22000 des documents indexés (lecture seule sur la base)."""

import csv
import sqlite3
from collections import Counter
from pathlib import Path
from typing import Dict, List

from fssc.classement.rules import CATEGORIES, classify

PROJECT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT / "data" / "fssc.db"
COLUMNS = ["Catégorie", "Libellé", "Clauses de référence", "Nature", "Fichier (chemin relatif)", "Statut indexation",
           "Passages", "Règle appliquée"]


def rows(conn: sqlite3.Connection) -> List[Dict[str, str]]:
    out = []
    for rel_path, status, passages in conn.execute(
            "SELECT rel_path, status, passages FROM documents ORDER BY rel_path"):
        code, rule = classify(rel_path)
        cat = CATEGORIES[code]
        out.append({
            "Catégorie": cat.code, "Libellé": cat.libelle, "Clauses de référence": cat.clauses,
            "Nature": cat.nature, "Fichier (chemin relatif)": rel_path, "Statut indexation": status or "",
            "Passages": str(passages or 0), "Règle appliquée": rule or "(aucune)",
        })
    return out


def summary(data: List[Dict[str, str]]) -> Counter:
    return Counter(r["Catégorie"] for r in data)


def write_csv(data: List[Dict[str, str]], target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    with open(target, "w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=COLUMNS, delimiter=";")
        writer.writeheader()
        for r in data:
            writer.writerow({c: r[c] for c in COLUMNS})


def export(target: Path, db_path: Path = DB_PATH) -> Counter:
    with sqlite3.connect(f"file:{db_path}?mode=ro", uri=True) as conn:
        data = rows(conn)
    write_csv(data, target)
    return summary(data)


if __name__ == "__main__":
    import sys
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else PROJECT / "reports" / "classement_documents_FSSC22000.csv"
    counts = export(out)
    for code, n in counts.most_common():
        print(f"{code:6} {n:5}  {CATEGORIES[code].libelle}")
    print("total", sum(counts.values()), "->", out)
