"""Command line.

  python -m fssc.index index  --inventory <inventory.csv> --source <dossier>
  python -m fssc.index search "<texte>"
"""

import argparse
import csv
import logging
import sqlite3
import sys
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from fssc.index import store

PROJECT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT / "data" / "fssc.db"
LOGS = PROJECT / "logs"
EXTRACTABLE_LABEL = "Extraction directe"


def _connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    store.init_db(conn)
    return conn


def _rows_from_inventory(inventory: Path) -> List[dict]:
    with open(inventory, encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh, delimiter=";")
        return [
            {
                "rel_path": r["chemin_relatif"],
                "size_bytes": int(r["taille_octets"]),
                "modified": r["date_modification"],
            }
            for r in reader
            if r["traitement"] == EXTRACTABLE_LABEL
        ]


def cmd_index(args) -> int:
    LOGS.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    handler = logging.FileHandler(LOGS / f"extraction_{stamp}.log", encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logging.getLogger("fssc.index").addHandler(handler)
    logging.getLogger("fssc.index").setLevel(logging.INFO)
    try:
        rows = _rows_from_inventory(Path(args.inventory))
        conn = _connect()
        print(f"Fichiers à extraire : {len(rows)}")
        report = store.index_batch(conn, Path(args.source), rows)
        conn.close()
        print("Résultat :")
        print(f"  extraits avec texte : {report['ok']}")
        print(f"  sans texte (scans probables) : {report['no_text']}")
        print(f"  erreurs : {report['error']}")
        print(f"  déjà indexés, ignorés : {report['skipped']}")
        return 0
    finally:
        logging.getLogger("fssc.index").removeHandler(handler)
        handler.close()


def cmd_search(args) -> int:
    conn = _connect()
    hits = store.search(conn, args.text, limit=args.limit)
    conn.close()
    if not hits:
        print("Aucun résultat.")
        return 0
    for h in hits:
        print(f"{h['rel_path']}  —  {h['location']}")
        print(f"    {h['snippet']}")
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m fssc.index")
    sub = parser.add_subparsers(dest="command", required=True)

    p_index = sub.add_parser("index", help="extraire et indexer les fichiers")
    p_index.add_argument("--inventory", required=True)
    p_index.add_argument("--source", required=True)
    p_index.set_defaults(func=cmd_index)

    p_search = sub.add_parser("search", help="rechercher dans les documents")
    p_search.add_argument("text")
    p_search.add_argument("--limit", type=int, default=20)
    p_search.set_defaults(func=cmd_search)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
