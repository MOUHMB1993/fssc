"""Startup tasks: daily backup (once per day) and migrations (with a mandatory backup first).

Called once per Streamlit server process (see app/main.py). Never restores anything.
"""

import sqlite3
from pathlib import Path
from typing import Optional

from fssc.core import backup as bk
from fssc.core import migrations as mg


def run_startup(db_path: Optional[Path] = None, daily_folder: Optional[Path] = None,
                pre_folder: Optional[Path] = None) -> dict:
    db_path = db_path or bk.DB_PATH
    result = {"daily_backup": None, "migrated": [], "error": None}
    if not db_path.exists():
        result["error"] = "Base absente : rien à sauvegarder ni à migrer."
        return result
    created = bk.ensure_daily_backup(db_path, folder=daily_folder)
    result["daily_backup"] = created.name if created else None

    conn = sqlite3.connect(str(db_path), timeout=bk.TIMEOUT_SECONDS)
    try:
        pend = mg.pending(conn)
        if pend:
            try:
                pre = bk.backup_before_migration(pend[-1].version, db_path, pre_folder)
            except bk.BackupError as exc:
                result["error"] = f"Migration annulée : {exc}"
                return result
            try:
                result["migrated"] = mg.migrate(conn)
                result["pre_migration_backup"] = pre.name
            except mg.MigrationError as exc:
                result["error"] = str(exc)
                bk.log(f"migration échouée : {exc}")
    finally:
        conn.close()
    return result


def describe(db_path: Optional[Path] = None) -> dict:
    db_path = db_path or bk.DB_PATH
    conn = sqlite3.connect(f"file:{db_path.as_posix()}?mode=ro", uri=True, timeout=bk.TIMEOUT_SECONDS)
    try:
        return mg.status(conn)
    finally:
        conn.close()
