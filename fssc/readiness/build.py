"""Phase 5: audit checklist (CSV) and readiness report (Markdown, French).

Both outputs are built only from the local database. Nothing here calls the AI or
reads the source folder. A requirement is shown as covered only when a link is
confirmed by the user, and the report never states that the factory conforms.
"""

import csv
import sqlite3
from datetime import date
from pathlib import Path
from typing import Dict, List

from fssc.evidence import registry as reg

PROJECT = Path(__file__).resolve().parents[2]
REPORTS = PROJECT / "reports"
DISCLAIMER = ("Ce rapport résume les preuves confirmées dans la base locale. Il ne démontre pas la "
              "conformité : seul l'auditeur de l'organisme de certification peut conclure.")


def _count(conn: sqlite3.Connection, sql: str, args: tuple) -> int:
    return conn.execute(sql, args).fetchone()[0]


def _confirmed_links(conn: sqlite3.Connection, referentiel: str, numero: str) -> List[tuple]:
    return conn.execute(
        """SELECT rel_path, location, date_preuve, second_confirme_le FROM evidence_links
           WHERE referentiel=? AND numero=? AND statut='confirme'
           ORDER BY date_preuve DESC, id""",
        (referentiel, numero),
    ).fetchall()


def checklist_rows(conn: sqlite3.Connection, today: date) -> List[Dict]:
    """One row per requirement, with its state and the next action."""
    rows = []
    chapters = reg.chapter_clauses(conn)
    clauses = conn.execute(
        "SELECT referentiel, numero, titre FROM clauses ORDER BY referentiel, rowid"
    ).fetchall()
    for referentiel, numero, titre in clauses:
        confirmed = _confirmed_links(conn, referentiel, numero)
        proposed = _count(conn,
                          "SELECT COUNT(*) FROM evidence_links WHERE referentiel=? AND numero=? AND statut='propose'",
                          (referentiel, numero))
        car_open = _count(conn,
                          "SELECT COUNT(*) FROM findings WHERE clause=? AND (statut IS NULL OR statut != ?)",
                          (numero, reg.CLOS_CONFIRME))
        preuve = ""
        if (referentiel, numero) in chapters:
            rows.append({"referentiel": referentiel, "numero": numero, "titre": titre,
                         "type": "chapitre", "etat": "Titre de chapitre (couvert par ses sous-exigences)",
                         "preuve_confirmee": "", "liens_proposes": 0, "car_ouvertes": car_open,
                         "action_suivante": "Aucune action directe"
                         + (f" ; suivre la CAR ouverte ({car_open})" if car_open else "")})
            continue
        if not confirmed:
            etat = "Aucune preuve confirmée" if not proposed else "Lien proposé à confirmer"
            action = ("Chercher ou désigner une preuve" if not proposed
                      else "Relire le lien proposé, puis confirmer ou rejeter")
        else:
            best = confirmed[0]
            preuve = f"{best[0]} ({best[1]}), date écrite {best[2]}"
            if all(reg._too_old(c[2], today, reg.DEFAULT_MAX_AGE_DAYS) for c in confirmed):
                etat, action = "Preuve ancienne", "Renouveler la preuve"
            elif any(c[3] is None for c in confirmed):
                etat, action = "Preuve confirmée, seconde confirmation à faire", "Reconfirmer après relecture"
            else:
                etat, action = "Preuve confirmée (deux confirmations)", "Aucune action sur la preuve"
        if car_open:
            action = f"{action} ; suivre la CAR ouverte ({car_open})"
        rows.append({"referentiel": referentiel, "numero": numero, "titre": titre, "type": "exigence",
                     "etat": etat, "preuve_confirmee": preuve, "liens_proposes": proposed,
                     "car_ouvertes": car_open, "action_suivante": action})
    return rows


def write_checklist(rows: List[Dict], path: Path) -> None:
    fields = ["referentiel", "numero", "titre", "type", "etat", "preuve_confirmee",
              "liens_proposes", "car_ouvertes", "action_suivante"]
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, delimiter=";")
        writer.writeheader()
        writer.writerows(rows)


def render_report(conn: sqlite3.Connection, today: date) -> str:
    rows = checklist_rows(conn, today)
    gaps = reg.gaps(conn, today=today)
    requirements = [r for r in rows if r["type"] == "exigence"]
    chapters = [r for r in rows if r["type"] == "chapitre"]
    total = len(requirements)
    covered = [r for r in requirements if r["preuve_confirmee"]]
    sans_preuve = [r for r in requirements if not r["preuve_confirmee"]]
    second_todo = reg.pending_second_confirmation(conn)
    proposals = conn.execute(
        """SELECT referentiel, numero, rel_path, location FROM evidence_links
           WHERE statut='propose' ORDER BY id"""
    ).fetchall()
    car = gaps["car_ouvertes"]

    lines = [
        "# Rapport de préparation à l'audit FSSC 22000 v7",
        "",
        f"Date de génération : {today.isoformat()}",
        "",
        f"> {DISCLAIMER}",
        "",
        "## 1. Chiffres",
        "",
        f"- Exigences listées : **{total}** (hors {len(chapters)} titres de chapitre)",
        f"- Exigences avec preuve confirmée : **{len(covered)}**",
        f"- Exigences sans preuve confirmée : **{len(sans_preuve)}**",
        f"- Preuves anciennes à renouveler (plus de 365 jours) : **{len(gaps['preuve_ancienne'])}**",
        f"- Preuves confirmées en attente de seconde confirmation : **{len(second_todo)}**",
        f"- Liens proposés à décider : **{len(proposals)}**",
        f"- CAR non clôturées : **{len(car)}**",
        "",
        "## 2. Exigences sans preuve confirmée",
        "",
    ]
    lines += [f"- {g['referentiel']} {g['numero']} — {g['titre']}" for g in sans_preuve] or ["Aucune."]
    lines += ["", "## 3. Preuves à renouveler", ""]
    lines += [f"- {g['numero']} — {g['titre']} (dates : {g['dates']})" for g in gaps["preuve_ancienne"]] or ["Aucune."]
    lines += ["", "## 4. CAR non clôturées", ""]
    lines += [f"- {c['annee']} · clause {c['clause']} — {c['constat']} ({c['statut']})" for c in car] or ["Aucune."]
    lines += ["", "## 5. Liens proposés à décider", ""]
    lines += [f"- {n} — {p} ({l})" for _, n, p, l in proposals] or ["Aucun."]
    lines += ["", "## 6. Limites", "",
              "- Les liens ne deviennent des preuves qu'après confirmation avec une date écrite dans le document.",
              "- Une CAR n'est close que si son statut est « CLOS CONFIRMÉ » (confirmation de l'organisme certificateur).",
              "- Les numéros de page ou de feuille proviennent de l'extraction ; à vérifier sur le document d'origine.",
              ""]
    return "\n".join(lines)


def generate(conn: sqlite3.Connection, today: date, out_dir: Path = REPORTS) -> Dict[str, Path]:
    stamp = today.isoformat()
    checklist = out_dir / f"checklist_audit_{stamp}.csv"
    report = out_dir / f"rapport_preparation_audit_{stamp}.md"
    write_checklist(checklist_rows(conn, today), checklist)
    out_dir.mkdir(parents=True, exist_ok=True)
    report.write_text(render_report(conn, today), encoding="utf-8")
    return {"checklist": checklist, "report": report}
