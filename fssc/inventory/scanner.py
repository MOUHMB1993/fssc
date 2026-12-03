"""Read-only recursive scan of the source folder.

Only directory listings and file metadata are read (os.scandir / stat).
No source file is ever opened, written, renamed or deleted.
"""

import os
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterator, List

from fssc.inventory.handling import classify_handling

ROOT_LABEL = "(racine)"


@dataclass(frozen=True)
class FileRecord:
    rel_path: str
    name: str
    extension: str
    size_bytes: int
    modified: str
    top_folder: str
    depth: int
    path_length: int
    handling: str


@dataclass(frozen=True)
class ScanError:
    rel_path: str
    error_type: str
    message: str


def _long_path(path: str) -> str:
    """Use the Windows extended-length prefix so paths over 260 characters work."""
    if os.name == "nt" and not path.startswith("\\\\?\\"):
        return "\\\\?\\" + path
    return path


def scan(root: Path, errors: List[ScanError]) -> Iterator[FileRecord]:
    """Yield a FileRecord for every regular file under root; append problems to errors."""
    root_str = str(root)
    stack = [""]  # relative directory paths, "" is the root itself

    while stack:
        rel_dir = stack.pop()
        abs_dir = os.path.join(root_str, rel_dir) if rel_dir else root_str
        try:
            with os.scandir(_long_path(abs_dir)) as entries:
                entry_list = list(entries)
        except OSError as exc:
            errors.append(ScanError(rel_dir or ".", type(exc).__name__, str(exc)))
            continue

        for entry in entry_list:
            rel_path = os.path.join(rel_dir, entry.name) if rel_dir else entry.name
            try:
                if entry.is_symlink():
                    continue
                if entry.is_dir(follow_symlinks=False):
                    stack.append(rel_path)
                    continue
                if not entry.is_file(follow_symlinks=False):
                    continue
                st = entry.stat(follow_symlinks=False)
            except OSError as exc:
                errors.append(ScanError(rel_path, type(exc).__name__, str(exc)))
                continue

            parts = rel_path.split(os.sep)
            top = parts[0] if len(parts) > 1 else ROOT_LABEL
            extension = os.path.splitext(entry.name)[1].lower()
            yield FileRecord(
                rel_path=rel_path,
                name=entry.name,
                extension=extension,
                size_bytes=st.st_size,
                modified=datetime.fromtimestamp(st.st_mtime).isoformat(timespec="seconds"),
                top_folder=top,
                depth=len(parts) - 1,
                path_length=len(os.path.join(root_str, rel_path)),
                handling=classify_handling(entry.name),
            )
