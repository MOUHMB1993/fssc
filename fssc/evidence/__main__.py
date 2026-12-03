"""Command line.

  python -m fssc.evidence import-car [--csv reports\\car_suivi_2024_2025.csv]
  python -m fssc.evidence lacunes
"""

import argparse
import csv
import sqlite3
import sys
from datetime import date
from pathlib import Path
from typing import List, Optional

from fssc.evidence import registry

PROJECT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT / "data" / "fssc.db"
DEFAULT_CAR = PROJECT / "reports" / "car_suivi_2024_2025.csv"
LACUNES_REPORT = PROJECT / "reports" / "lacunes_2026-12-03.csv"


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH))
    registry.init_schema(conn)
    return conn


def cmd_import_car(args) -> int:
    conn = _connect()
    count = registry.import_findings(conn, Path(args.csv))
    conn.close()
    print(f"CAR importés ou mis à jour : {count}")
    return 0


def cmd_lacunes(args) -> int:
    conn = _connect()
    result = registry.gaps(conn, today=date.today(), max_age_days=args.max_age)
    conn.close()
    with open(LACUNES_REPORT, "w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.writer(fh, delimiter=";")
        writer.writerow(["type", "référentiel", "numéro ou année/clause", "détail", "statut"])
        for c in result["sans_preuve"]:
            writer.writerow(["exigence sans preuve confirmée", c["referentiel"], c["numero"], c["titre"], "OUVERT"])
        for c in result["preuve_ancienne"]:
            writer.writerow(["preuve plus ancienne que le seuil", c["referentiel"], c["numero"],
                             f"{c['titre']} (dates : {c['dates']})", "À RENOUVELER"])
        for c in result["car_ouvertes"]:
            writer.writerow(["CAR non clôturée", "", f"{c['annee']} {c['clause']}",
                             c["constat"], c["statut"]])
    print(f"Exigences sans preuve confirmée : {len(result['sans_preuve'])}")
    print(f"Preuves trop anciennes (seuil {args.max_age} jours) : {len(result['preuve_ancienne'])}")
    print(f"CAR non clôturées : {len(result['car_ouvertes'])}")
    print(f"Rapport : {LACUNES_REPORT}")
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m fssc.evidence")
    sub = parser.add_subparsers(dest="command", required=True)

    p_car = sub.add_parser("import-car", help="importer le suivi des CAR")
    p_car.add_argument("--csv", default=str(DEFAULT_CAR))
    p_car.set_defaults(func=cmd_import_car)

    p_gap = sub.add_parser("lacunes", help="produire la liste des lacunes")
    p_gap.add_argument("--max-age", type=int, default=registry.DEFAULT_MAX_AGE_DAYS)
    p_gap.set_defaults(func=cmd_lacunes)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
