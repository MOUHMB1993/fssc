"""Write the Phase 1 reports: inventory.csv, errors.csv and summary.json."""

import csv
import json
from collections import defaultdict
from pathlib import Path
from typing import Dict, Iterable, List

from fssc.inventory.handling import HANDLING_LABELS_FR
from fssc.inventory.scanner import FileRecord, ScanError

# UTF-8 with BOM and ';' separator so French Excel shows accents correctly.
_CSV_ENCODING = "utf-8-sig"
_DELIMITER = ";"

INVENTORY_COLUMNS = [
    "chemin_relatif", "nom", "extension", "taille_octets", "taille_mo",
    "date_modification", "dossier_principal", "profondeur",
    "longueur_chemin", "traitement",
]
ERROR_COLUMNS = ["chemin_relatif", "type_erreur", "message"]

LONG_PATH_THRESHOLD = 240
LARGEST_FILES_COUNT = 20


def write_inventory_csv(records: Iterable[FileRecord], path: Path) -> int:
    count = 0
    with open(path, "w", encoding=_CSV_ENCODING, newline="") as fh:
        writer = csv.writer(fh, delimiter=_DELIMITER)
        writer.writerow(INVENTORY_COLUMNS)
        for r in records:
            size_mb = f"{r.size_bytes / (1024 * 1024):.2f}".replace(".", ",")
            writer.writerow([
                r.rel_path, r.name, r.extension, r.size_bytes, size_mb,
                r.modified, r.top_folder, r.depth, r.path_length,
                HANDLING_LABELS_FR.get(r.handling, r.handling),
            ])
            count += 1
    return count


def write_errors_csv(errors: Iterable[ScanError], path: Path) -> int:
    count = 0
    with open(path, "w", encoding=_CSV_ENCODING, newline="") as fh:
        writer = csv.writer(fh, delimiter=_DELIMITER)
        writer.writerow(ERROR_COLUMNS)
        for e in errors:
            writer.writerow([e.rel_path, e.error_type, e.message])
            count += 1
    return count


def _bucket() -> Dict[str, int]:
    return {"count": 0, "bytes": 0}


def build_summary(
    records: List[FileRecord],
    errors: List[ScanError],
    source_root: str,
    started: str,
    finished: str,
) -> dict:
    by_extension: Dict[str, Dict[str, int]] = defaultdict(_bucket)
    by_folder: Dict[str, Dict[str, int]] = defaultdict(_bucket)
    by_handling: Dict[str, Dict[str, int]] = {k: _bucket() for k in HANDLING_LABELS_FR}
    name_size_groups: Dict[tuple, int] = defaultdict(int)
    total_bytes = 0
    empty_files = 0
    long_paths = 0

    for r in records:
        total_bytes += r.size_bytes
        for bucket, key in ((by_extension, r.extension or "(aucune)"),
                            (by_folder, r.top_folder)):
            bucket[key]["count"] += 1
            bucket[key]["bytes"] += r.size_bytes
        by_handling[r.handling]["count"] += 1
        by_handling[r.handling]["bytes"] += r.size_bytes
        if r.size_bytes == 0:
            empty_files += 1
        if r.path_length > LONG_PATH_THRESHOLD:
            long_paths += 1
        if r.handling != "temp_or_system" and r.size_bytes > 0:
            name_size_groups[(r.name.lower(), r.size_bytes)] += 1

    dup_groups = [n for n in name_size_groups.values() if n >= 2]
    largest = sorted(records, key=lambda r: r.size_bytes, reverse=True)[:LARGEST_FILES_COUNT]

    return {
        "source_root": source_root,
        "scan_started": started,
        "scan_finished": finished,
        "total_files": len(records),
        "total_bytes": total_bytes,
        "total_gb": round(total_bytes / (1024 ** 3), 3),
        "by_extension": dict(by_extension),
        "by_top_folder": dict(by_folder),
        "by_handling": {
            key: {"label_fr": HANDLING_LABELS_FR[key], **vals}
            for key, vals in by_handling.items()
        },
        "largest_files": [
            {"rel_path": r.rel_path, "size_bytes": r.size_bytes} for r in largest
        ],
        "empty_files_count": empty_files,
        "long_paths_over_240_count": long_paths,
        "likely_duplicates": {"groups": len(dup_groups), "files": sum(dup_groups)},
        "error_count": len(errors),
    }


def write_summary_json(summary: dict, path: Path) -> None:
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, ensure_ascii=False, indent=2)
