"""Explicit, safe restoration of data/fssc.db from a backup file.

Never run automatically. Steps, each of which must succeed before the next:
1. Check that the chosen backup passes integrity_check and contains the core tables.
2. Save the current database to backups/pre_restore/ (safety copy).
3. Copy the backup to a temporary file next to the database, and check it again.
4. Replace the active database with the verified temporary file (atomic on the same disk).
If any step fails, the active database is left untouched.
"""

import os
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional

from fssc.core import backup as bk

CORE_TABLES = ("documents", "passages", "clauses")


class RestoreError(RuntimeError):
    pass


def _has_core_tables(path: Path) -> None:
    conn = sqlite3.connect(f"file:{path.as_posix()}?mode=ro", uri=True, timeout=bk.TIMEOUT_SECONDS)
    try:
        names = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    finally:
        conn.close()
    missing = [t for t in CORE_TABLES if t not in names]
    if missing:
        raise RestoreError(f"Sauvegarde incomplète, tables absentes : {', '.join(missing)}")


def restore(backup_file: Path, target: Optional[Path] = None, confirm: bool = False,
            safety_folder: Optional[Path] = None) -> Path:
    """Restore backup_file over target. Requires confirm=True. Returns the safety copy path."""
    target = target or bk.DB_PATH
    safety_folder = safety_folder or bk.PRE_RESTORE
    if not confirm:
        raise RestoreError("La restauration exige une confirmation explicite (confirm=True).")
    backup_file = Path(backup_file)
    if not backup_file.exists():
        raise RestoreError(f"Fichier introuvable : {backup_file}")
    try:
        bk.verify(backup_file)
        _has_core_tables(backup_file)
    except bk.BackupError as exc:
        raise RestoreError(str(exc)) from exc

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    try:
        safety = bk.copy_database(target, safety_folder / f"fssc_pre_restore_{stamp}.db")
    except bk.BackupError as exc:
        raise RestoreError(f"Sauvegarde de sécurité impossible, restauration annulée : {exc}") from exc

    staged = target.with_name(f"{target.stem}_restore_tmp.db")
    try:
        if staged.exists():
            staged.unlink()
        bk.copy_database(backup_file, staged)
        _has_core_tables(staged)
        os.replace(staged, target)
    except (bk.BackupError, RestoreError, OSError, sqlite3.Error) as exc:
        if staged.exists():
            staged.unlink()
        raise RestoreError(
            f"Restauration annulée, la base actuelle est intacte ({exc}). "
            f"Si le message parle d'accès refusé, fermez l'application (run.bat) et réessayez."
        ) from exc

    bk.verify(target)
    bk.log(f"restauration depuis {backup_file.name} ; sauvegarde de sécurité : {safety.name}")
    return safety
