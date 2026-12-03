"""Contractual and confidential documents: detection and exclusion rules.

Rules applied in this phase:
- Original contractual files are never deleted, moved, renamed or modified.
- Git excludes data/converted/ contract copies (see .gitignore and docs/operations).
- File-level backups do not exist for data/converted/ (only the SQLite database is backed up).
- The SQLite database still contains text extracted from contract documents that sit in the
  source folder. That text is NOT removed here: removing it would change the index. See
  docs/operations/GIT_AND_CONFIDENTIALITY.md for the limitation and the proposal.
"""

import sqlite3
from pathlib import Path
from typing import List

from fssc.core import backup as bk

# Lower-case fragments that identify a contractual or confidential document.
CONTRACT_MARKERS = (
    "contrat",
    "licence",
    "cahier des charges",
    "cahier_des_charges",
    "cdc ",
    "qualipro",
)


def is_contractual(name: str) -> bool:
    lowered = name.lower().replace("\\", "/")
    return any(marker in lowered for marker in CONTRACT_MARKERS)


def converted_contract_files(project: Path = bk.PROJECT) -> List[str]:
    """Files under data/converted/ that match a contract marker (relative paths)."""
    base = project / "data" / "converted"
    if not base.exists():
        return []
    found = []
    for path in base.rglob("*"):
        if path.is_file():
            rel = path.relative_to(project).as_posix()
            if is_contractual(rel):
                found.append(rel)
    return sorted(found)


def indexed_contract_documents(conn: sqlite3.Connection) -> List[str]:
    """Documents of the index (from the read-only source) whose path looks contractual."""
    rows = conn.execute("SELECT rel_path FROM documents ORDER BY rel_path").fetchall()
    return [r[0] for r in rows if is_contractual(r[0])]


def report(db_path: Path = bk.DB_PATH, project: Path = bk.PROJECT) -> dict:
    conn = sqlite3.connect(f"file:{db_path.as_posix()}?mode=ro", uri=True, timeout=bk.TIMEOUT_SECONDS)
    try:
        indexed = indexed_contract_documents(conn)
        passages = 0
        for rel in indexed:
            passages += conn.execute("SELECT COUNT(*) FROM passages WHERE rel_path = ?", (rel,)).fetchone()[0]
    finally:
        conn.close()
    return {
        "converted_files": converted_contract_files(project),
        "indexed_documents": indexed,
        "indexed_passages": passages,
    }
