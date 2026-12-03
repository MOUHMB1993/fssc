"""Command line: python -m fssc.inventory --source <dossier> --out <dossier>

Read-only on the source folder. Writes inventory.csv, errors.csv and summary.json
into a new inventory_<date-heure> folder inside --out. Never overwrites a previous run.
"""

import argparse
import logging
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from fssc.inventory.reports import (
    build_summary,
    write_errors_csv,
    write_inventory_csv,
    write_summary_json,
)
from fssc.inventory.scanner import scan

DEFAULT_LOGS = Path(__file__).resolve().parents[2] / "logs"
EXIT_OK = 0
EXIT_BAD_ARGUMENTS = 2


def _is_inside(child: Path, parent: Path) -> bool:
    c = os.path.normcase(str(child.resolve()))
    p = os.path.normcase(str(parent.resolve()))
    return c == p or c.startswith(p + os.sep)


def _unique_run_dir(base: Path, stamp: str) -> Path:
    candidate = base / f"inventory_{stamp}"
    counter = 2
    while candidate.exists():
        candidate = base / f"inventory_{stamp}_{counter}"
        counter += 1
    candidate.mkdir(parents=True)
    return candidate


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m fssc.inventory")
    parser.add_argument("--source", required=True, help="dossier source (lecture seule)")
    parser.add_argument("--out", required=True, help="dossier où créer le rapport")
    parser.add_argument("--logs", default=str(DEFAULT_LOGS), help="dossier des journaux")
    args = parser.parse_args(argv)

    source = Path(args.source)
    out_base = Path(args.out)
    logs_dir = Path(args.logs)

    if not source.is_dir():
        print(f"Erreur : le dossier source n'existe pas : {source}")
        return EXIT_BAD_ARGUMENTS
    if _is_inside(out_base, source):
        print("Erreur : le dossier de sortie ne doit pas être à l'intérieur du dossier source.")
        return EXIT_BAD_ARGUMENTS

    logs_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    logger = logging.getLogger("fssc.inventory")
    logger.setLevel(logging.INFO)
    handler = logging.FileHandler(logs_dir / f"inventory_{stamp}.log", encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logger.addHandler(handler)

    try:
        out_base.mkdir(parents=True, exist_ok=True)
        run_dir = _unique_run_dir(out_base, stamp)
        started = datetime.now().isoformat(timespec="seconds")
        logger.info("Début du parcours : %s", source)

        errors = []
        records = list(scan(source, errors))
        for err in errors:
            logger.warning("Erreur de lecture %s : %s %s", err.rel_path, err.error_type, err.message)

        finished = datetime.now().isoformat(timespec="seconds")
        write_inventory_csv(records, run_dir / "inventory.csv")
        write_errors_csv(errors, run_dir / "errors.csv")
        summary = build_summary(records, errors, str(source), started, finished)
        write_summary_json(summary, run_dir / "summary.json")

        logger.info("Terminé : %d fichiers, %d erreurs, rapport dans %s",
                    len(records), len(errors), run_dir)
        print(f"Fichiers recensés : {len(records)}")
        print(f"Volume total : {summary['total_gb']} Go")
        print(f"Erreurs de lecture : {len(errors)}")
        print(f"Rapport : {run_dir}")
        return EXIT_OK
    finally:
        logger.removeHandler(handler)
        handler.close()


if __name__ == "__main__":
    sys.exit(main())
