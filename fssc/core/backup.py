"""Consistent SQLite backups of data/fssc.db.

Layout (all under backups/, excluded from Git):
  backups/daily/           fssc_daily_AAAA-MM-JJ.db      one per calendar day, last 10 kept
  backups/pre_migration/   fssc_pre_migration_vN_*.db    never pruned automatically
  backups/pre_restore/     fssc_pre_restore_*.db         never pruned automatically

Rules:
- Backups use the SQLite backup API (consistent even while the database is open).
- Each backup is written to a temporary name, checked with PRAGMA integrity_check, then renamed.
- The active database is never deleted, replaced or written by a backup.
- Failures (disk space, lock, permissions) are logged; the daily backup then does not block the app.
"""

import os
import shutil
import sqlite3
from datetime import date, datetime
from pathlib import Path
from typing import Optional

PROJECT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT / "data" / "fssc.db"
BACKUPS = PROJECT / "backups"
DAILY = BACKUPS / "daily"
PRE_MIGRATION = BACKUPS / "pre_migration"
PRE_RESTORE = BACKUPS / "pre_restore"
LOG_FILE = PROJECT / "logs" / "backup.log"
KEEP_DAILY = 10
TIMEOUT_SECONDS = 15


class BackupError(RuntimeError):
    pass


def log(message: str) -> None:
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as fh:
        fh.write(f"{datetime.now().isoformat(timespec='seconds')} {message}\n")


def _readonly(path: Path) -> sqlite3.Connection:
    uri = f"file:{path.as_posix()}?mode=ro"
    return sqlite3.connect(uri, uri=True, timeout=TIMEOUT_SECONDS)


def verify(path: Path) -> None:
    """Raise BackupError unless the database file passes PRAGMA integrity_check."""
    try:
        conn = _readonly(path)
        try:
            result = conn.execute("PRAGMA integrity_check").fetchone()[0]
        finally:
            conn.close()
    except sqlite3.Error as exc:
        raise BackupError(f"Contrôle d'intégrité impossible pour {path.name} : {exc}") from exc
    if result != "ok":
        raise BackupError(f"Intégrité invalide pour {path.name} : {result}")


def _check_disk(folder: Path, source: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    needed = source.stat().st_size * 2 + 50 * 1024 * 1024  # copy + margin
    free = shutil.disk_usage(folder).free
    if free < needed:
        raise BackupError(f"Espace disque insuffisant : {free // 2**20} Mo libres, "
                          f"{needed // 2**20} Mo nécessaires.")


def copy_database(source: Path, target: Path) -> Path:
    """Consistent copy of source into target, verified before it gets its final name."""
    if target.exists():
        raise BackupError(f"La sauvegarde existe déjà : {target.name}")
    _check_disk(target.parent, source)
    tmp = target.with_suffix(".tmp")
    if tmp.exists():
        tmp.unlink()
    try:
        src = _readonly(source)
        dst = sqlite3.connect(str(tmp), timeout=TIMEOUT_SECONDS)
        try:
            src.backup(dst)
        finally:
            dst.close()
            src.close()
        verify(tmp)
        os.replace(tmp, target)
    except (sqlite3.Error, OSError) as exc:
        if tmp.exists():
            tmp.unlink()
        raise BackupError(f"Sauvegarde échouée ({target.name}) : {exc}") from exc
    return target


def ensure_daily_backup(source: Optional[Path] = None, today: Optional[date] = None,
                        keep: int = KEEP_DAILY, folder: Optional[Path] = None) -> Optional[Path]:
    """Create today's backup if it does not exist. Returns the new file, or None."""
    source = source or DB_PATH
    folder = folder or DAILY
    if not source.exists():
        return None
    today = today or date.today()
    target = folder / f"fssc_daily_{today.isoformat()}.db"
    if target.exists():
        return None  # already done today: repeated starts do not create copies
    try:
        created = copy_database(source, target)
        log(f"sauvegarde quotidienne créée : {created.name}")
    except (BackupError, OSError) as exc:
        log(f"sauvegarde quotidienne échouée : {exc}")
        return None
    prune_daily(folder, keep)
    return created


def prune_daily(folder: Optional[Path] = None, keep: int = KEEP_DAILY) -> list:
    """Delete the oldest daily backups beyond `keep`. Only files matching the daily pattern."""
    folder = folder or DAILY
    if keep < 1:
        raise ValueError("keep doit être au moins 1 : une rotation à 0 supprimerait toutes les copies.")
    files = sorted(folder.glob("fssc_daily_????-??-??.db"))
    removed = []
    for old in files[:-keep]:
        old.unlink()
        removed.append(old.name)
        log(f"ancienne sauvegarde quotidienne supprimée : {old.name}")
    return removed


def backup_before_migration(version: int, source: Optional[Path] = None,
                            folder: Optional[Path] = None) -> Path:
    """Mandatory copy before any migration. Raises BackupError on failure (migration must not start)."""
    source = source or DB_PATH
    folder = folder or PRE_MIGRATION
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    target = folder / f"fssc_pre_migration_v{version}_{stamp}.db"
    created = copy_database(source, target)
    log(f"sauvegarde avant migration v{version} : {created.name}")
    return created


def list_backups(folder: Path) -> list:
    return sorted(p.name for p in folder.glob("*.db")) if folder.exists() else []
