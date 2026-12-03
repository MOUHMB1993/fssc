"""Retrieve the few passages an AI answer may use, each with its citation.

Only passages from the local index are returned. Nothing is sent anywhere by this module.
"""

import re
import sqlite3
from dataclasses import dataclass
from typing import List

MAX_PASSAGES = 6
MAX_CHARS_PER_PASSAGE = 800


@dataclass(frozen=True)
class Excerpt:
    rel_path: str
    location: str
    text: str

    @property
    def citation(self) -> str:
        return f"{self.rel_path} — {self.location}"


def _fts_query(question: str) -> str:
    words = [w.replace('"', '""') for w in re.findall(r"\w+", question) if len(w) > 2]
    return " OR ".join(f'"{w}"' for w in words[:12])


def retrieve(conn: sqlite3.Connection, question: str, limit: int = MAX_PASSAGES) -> List[Excerpt]:
    query = _fts_query(question)
    if not query:
        return []
    rows = conn.execute(
        """SELECT rel_path, location, text FROM passages
           WHERE passages MATCH ? ORDER BY rank LIMIT ?""",
        (query, limit),
    ).fetchall()
    return [
        Excerpt(rel, loc, re.sub(r"\s+", " ", text).strip()[:MAX_CHARS_PER_PASSAGE])
        for rel, loc, text in rows
    ]
