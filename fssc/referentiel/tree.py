"""Arbre « chapitre → exigence → documents du dossier » (lecture seule sur la base).

Pour chaque exigence :
- les preuves : liens confirmés ou proposés (fichier + page ou feuille) du registre de preuves ;
- le dossier probable : dossiers de l'entreprise où chercher (indication, pas une preuve).
"""

import csv
import io
import sqlite3
from pathlib import Path
from typing import Dict, List, Optional

from fssc.evidence import registry
from fssc.referentiel import folders as fd

ETAT_CONFIRME = "Preuve confirmée"
ETAT_PROPOSE = "Lien proposé, à confirmer"
ETAT_AUCUNE = "Aucune preuve"
ETAT_RENVOI = "Renvoi vers ISO 22002-100"
ETAT_TITRE = "Titre de chapitre"
REFERENTIELS = ("ISO 22000:2018", "FSSC 22000 v7 — 2.5", "ISO 22002-1:2025", "ISO 22002-100:2025")
POINTER_TEXT = "the requirements in iso 22002-100 shall apply."


def _top(referentiel: str, numero: str) -> str:
    parts = numero.split(".")
    if referentiel.startswith("FSSC"):
        return ".".join(parts[:3]) if len(parts) >= 3 else numero
    return parts[0]


def _doc_count(paths: List[str], prefix: str) -> int:
    wanted = prefix.casefold()
    return sum(1 for p in paths if p.replace("/", "\\").casefold().startswith(wanted))


def _is_pointer(referentiel: str, extrait: str) -> bool:
    text = (extrait or "").strip().casefold()
    return (referentiel == "ISO 22002-1:2025" and text.startswith(POINTER_TEXT)
            and "and the following" not in text)


def build(conn: sqlite3.Connection, referentiel: Optional[str] = None) -> List[Dict]:
    """Chapitres (liste ordonnée) avec leurs exigences. Un seul référentiel si demandé."""
    all_paths = [r[0] for r in conn.execute("SELECT rel_path FROM documents")]
    headings = registry.chapter_clauses(conn)
    links: Dict[tuple, Dict[str, list]] = {}
    for ref, num, path, loc, statut, date_preuve in conn.execute(
            "SELECT referentiel, numero, rel_path, location, statut, date_preuve FROM evidence_links "
            "WHERE statut IN ('confirme', 'propose') ORDER BY id"):
        links.setdefault((ref, num), {"confirme": [], "propose": []})[statut].append(
            {"rel_path": path, "location": loc or "", "date_preuve": date_preuve or ""})
    chapters: Dict[tuple, Dict] = {}
    order: List[tuple] = []
    wanted = [referentiel] if referentiel else list(REFERENTIELS)
    for ref in wanted:
        for num, titre, extrait, source, page in conn.execute(
                "SELECT numero, titre, coalesce(extrait, ''), coalesce(source, ''), page FROM clauses "
                "WHERE referentiel=? ORDER BY rowid", (ref,)):
            if ref.startswith("FSSC") and num == "2.5":
                continue
            key = (ref, _top(ref, num))
            chapter = chapters.get(key)
            if chapter is None:
                chapter = {"referentiel": ref, "chapitre": key[1], "titre": "", "exigences": []}
                chapters[key] = chapter
                order.append(key)
            title = fd.display_title(ref, titre, extrait)
            if num == key[1] and (ref, num) in headings:
                chapter["titre"] = title
                continue
            is_heading = (ref, num) in headings
            if is_heading:
                etat = ETAT_TITRE
            elif _is_pointer(ref, extrait):
                etat = ETAT_RENVOI
            else:
                found = links.get((ref, num), {"confirme": [], "propose": []})
                etat = ETAT_CONFIRME if found["confirme"] else ETAT_PROPOSE if found["propose"] else ETAT_AUCUNE
            found = links.get((ref, num), {"confirme": [], "propose": []})
            dossiers = [{"dossier": p, "documents": _doc_count(all_paths, p)}
                        for p in fd.folders_for(ref, num)] if not is_heading else []
            chapter["exigences"].append({
                "numero": num, "titre": title, "texte": extrait, "etat": etat, "source": source, "page": page,
                "confirmes": found["confirme"], "proposes": found["propose"], "dossiers": dossiers,
            })
            if num == key[1] and not chapter["titre"]:
                chapter["titre"] = title
    for key in order:
        chapter = chapters[key]
        if not chapter["titre"]:
            chapter["titre"] = (fd.ISO22002_CHAPTERS.get(key[1], "") if key[0].startswith("ISO 22002") else "")
    return [chapters[k] for k in order]


COLUMNS = ["Référentiel", "Chapitre", "Titre du chapitre", "Clause", "Titre de l'exigence", "État",
           "Texte de l'exigence", "Page dans la norme", "Preuves confirmées (fichier — lieu)",
           "Liens proposés (fichier — lieu)", "Dossier(s) probable(s) (documents indexés)"]


def _join(items) -> str:
    return " | ".join(f"{i['rel_path']} — {i['location']}".strip(" —") for i in items)


def flat_rows(chapters: List[Dict]) -> List[Dict[str, str]]:
    rows = []
    for ch in chapters:
        for ex in ch["exigences"]:
            rows.append({
                "Référentiel": ch["referentiel"], "Chapitre": ch["chapitre"], "Titre du chapitre": ch["titre"],
                "Clause": ex["numero"], "Titre de l'exigence": ex["titre"], "État": ex["etat"],
                "Texte de l'exigence": ex["texte"], "Page dans la norme": str(ex["page"] or ""),
                "Preuves confirmées (fichier — lieu)": _join(ex["confirmes"]),
                "Liens proposés (fichier — lieu)": _join(ex["proposes"]),
                "Dossier(s) probable(s) (documents indexés)": " | ".join(
                    f"{d['dossier']} ({d['documents']})" for d in ex["dossiers"]),
            })
    return rows


def csv_bytes(chapters: List[Dict]) -> bytes:
    """CSV (séparateur « ; », UTF-8 avec BOM pour Excel)."""
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=COLUMNS, delimiter=";")
    writer.writeheader()
    writer.writerows(flat_rows(chapters))
    return buffer.getvalue().encode("utf-8-sig")


def write_csv(chapters: List[Dict], target: Path) -> int:
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(csv_bytes(chapters))
    return len(flat_rows(chapters))


if __name__ == "__main__":
    import sys
    project = Path(__file__).resolve().parents[2]
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else project / "reports" / "referentiel_exigences_dossier.csv"
    with sqlite3.connect(f"file:{project / 'data' / 'fssc.db'}?mode=ro", uri=True) as db:
        count = write_csv(build(db), out)
    print(count, "lignes ->", out)
