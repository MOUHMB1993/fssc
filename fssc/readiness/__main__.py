"""Command line: python -m fssc.readiness [--date AAAA-MM-JJ]

Writes reports\\checklist_audit_<date>.csv and reports\\rapport_preparation_audit_<date>.md.
"""

import argparse
import sqlite3
from datetime import date
from pathlib import Path

from fssc.evidence import registry as reg
from fssc.index import store
from fssc.readiness import build

PROJECT = Path(__file__).resolve().parents[2]
DB = PROJECT / "data" / "fssc.db"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--date", help="date du rapport (AAAA-MM-JJ), par défaut aujourd'hui")
    args = parser.parse_args()
    today = date.fromisoformat(args.date) if args.date else date.today()
    with sqlite3.connect(str(DB)) as conn:
        store.init_db(conn)
        reg.init_schema(conn)
        paths = build.generate(conn, today)
    for name, path in paths.items():
        print(f"{name} : {path}")


if __name__ == "__main__":
    main()
