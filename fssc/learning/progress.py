"""Progression de la formation : meilleur score par leçon, stocké dans la base locale."""

import sqlite3
from datetime import datetime
from typing import Dict

SCHEMA = """
CREATE TABLE IF NOT EXISTS learning_progress (
    lesson_id TEXT PRIMARY KEY,
    best_score INTEGER NOT NULL,
    total INTEGER NOT NULL,
    last_at TEXT NOT NULL
);
"""


def init_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA)


def score(questions: list, answers: Dict[int, int]) -> int:
    """Number of right answers. answers maps question index to the chosen option index."""
    return sum(1 for i, q in enumerate(questions) if answers.get(i) == q["bonne"])


def record(conn: sqlite3.Connection, lesson_id: str, points: int, total: int,
           now: datetime) -> None:
    """Keep the best score only."""
    conn.execute(
        """INSERT INTO learning_progress (lesson_id, best_score, total, last_at)
           VALUES (?, ?, ?, ?)
           ON CONFLICT(lesson_id) DO UPDATE SET
             best_score=MAX(best_score, excluded.best_score),
             total=excluded.total, last_at=excluded.last_at""",
        (lesson_id, points, total, now.isoformat(timespec="seconds")),
    )
    conn.commit()


def all_scores(conn: sqlite3.Connection) -> Dict[str, tuple]:
    return {row[0]: (row[1], row[2]) for row in conn.execute(
        "SELECT lesson_id, best_score, total FROM learning_progress")}
