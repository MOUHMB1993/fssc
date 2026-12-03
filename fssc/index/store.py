"""SQLite index: one row per file, FTS5 table with one row per passage (keeps its source)."""

import logging
import os
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Dict, Iterable, List

from fssc.extract.extractors import extract

log = logging.getLogger("fssc.index")

SCHEMA = """
CREATE TABLE IF NOT EXISTS documents (
    rel_path TEXT PRIMARY KEY,
    size_bytes INTEGER,
    modified TEXT,
    status TEXT,
    error TEXT,
    passages INTEGER,
    processed_at TEXT
);
CREATE VIRTUAL TABLE IF NOT EXISTS passages USING fts5(
    text,
    rel_path UNINDEXED,
    location UNINDEXED,
    tokenize = 'unicode61 remove_diacritics 2'
);
"""


def init_db(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA)


def _long(path: Path) -> str:
    """Windows extended-length path, so files with very long paths can be opened."""
    text = str(path)
    if os.name == "nt" and not text.startswith("\\\\?\\"):
        return "\\\\?\\" + text
    return text


def _already_done(conn: sqlite3.Connection, row: Dict) -> bool:
    found = conn.execute(
        "SELECT size_bytes, modified, status FROM documents WHERE rel_path = ?",
        (row["rel_path"],),
    ).fetchone()
    if found is None:
        return False
    size, modified, status = found
    return status in ("ok", "no_text") and size == row["size_bytes"] and modified == row["modified"]


def index_file(conn: sqlite3.Connection, source_root: Path, row: Dict) -> str:
    """Extract one file and replace its passages. Returns the status stored."""
    rel = row["rel_path"]
    conn.execute("DELETE FROM passages WHERE rel_path = ?", (rel,))
    status, error, count = "ok", None, 0
    try:
        for passage in extract(Path(_long(source_root / rel))):
            conn.execute(
                "INSERT INTO passages (text, rel_path, location) VALUES (?, ?, ?)",
                (passage.text, rel, passage.location),
            )
            count += 1
        if count == 0:
            status = "no_text"
    except Exception as exc:  # keep going: one bad file must not stop the batch
        status, error = "error", f"{type(exc).__name__}: {exc}"[:500]
        log.warning("Échec d'extraction %s : %s", rel, error)
    conn.execute(
        """INSERT INTO documents (rel_path, size_bytes, modified, status, error, passages, processed_at)
           VALUES (?, ?, ?, ?, ?, ?, ?)
           ON CONFLICT(rel_path) DO UPDATE SET size_bytes=excluded.size_bytes,
             modified=excluded.modified, status=excluded.status, error=excluded.error,
             passages=excluded.passages, processed_at=excluded.processed_at""",
        (rel, row["size_bytes"], row["modified"], status, error, count,
         datetime.now().isoformat(timespec="seconds")),
    )
    return status


def index_batch(conn: sqlite3.Connection, source_root: Path, rows: Iterable[Dict]) -> Dict[str, int]:
    """Index the given files, skipping those already indexed and unchanged. Commits per file."""
    report = {"ok": 0, "no_text": 0, "error": 0, "skipped": 0}
    for row in rows:
        if _already_done(conn, row):
            report["skipped"] += 1
            continue
        status = index_file(conn, source_root, row)
        report[status] += 1
        conn.commit()
    return report


def _fts_query(text: str) -> str:
    """Quote each word so punctuation and quotes in user input cannot break FTS syntax."""
    words = [w.replace('"', '""') for w in text.split() if w.strip()]
    return " ".join(f'"{w}"' for w in words)


def search(conn: sqlite3.Connection, text: str, limit: int = 50) -> List[Dict]:
    query = _fts_query(text)
    if not query:
        return []
    rows = conn.execute(
        """SELECT rel_path, location,
                  snippet(passages, 0, '[', ']', ' … ', 12)
           FROM passages WHERE passages MATCH ?
           ORDER BY rank LIMIT ?""",
        (query, limit),
    ).fetchall()
    return [{"rel_path": r[0], "location": r[1], "snippet": r[2]} for r in rows]
