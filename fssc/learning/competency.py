"""Progression et compétences de la formation.

Règles :
- Ouvrir une leçon ne la termine jamais.
- La connaissance théorique (QCM) est validée à partir des deux tiers de bonnes réponses.
  Une leçon est TERMINEE quand la connaissance théorique est validée.
- La compétence pratique est tracée séparément ; elle n'est validée que par un évaluateur
  identifié (opérateur configuré), jamais par l'application seule.
- L'historique des évaluations est conservé et ne peut être ni modifié ni supprimé (migration 4).
"""

import sqlite3
from datetime import datetime
from typing import Dict, List, Optional, Tuple

from fssc.core import audit
from fssc.learning import content, progress

PASS_RATIO_NUMERATOR, PASS_RATIO_DENOMINATOR = 2, 3  # two thirds of the answers

OPEN = "OUVERTE"
IN_PROGRESS = "EN_COURS"
DONE = "TERMINEE"

PRACTICE_NOT_ASSESSED = "NON_EVALUEE"
PRACTICE_VALID = "VALIDEE"
PRACTICE_NOT_VALID = "NON_VALIDEE"


def passed(points: int, total: int) -> bool:
    return total > 0 and points * PASS_RATIO_DENOMINATOR >= total * PASS_RATIO_NUMERATOR


def _iso(now: datetime) -> str:
    return now.isoformat(timespec="seconds")


def _ensure_row(conn: sqlite3.Connection, lesson_id: str, now: datetime) -> None:
    conn.execute(
        "INSERT OR IGNORE INTO learning_progress (lesson_id, best_score, total, last_at, statut, opened_at) "
        "VALUES (?, 0, 0, ?, ?, ?)",
        (lesson_id, _iso(now), OPEN, _iso(now)),
    )


def open_lesson(conn: sqlite3.Connection, lesson_id: str, now: datetime) -> None:
    """Record that the lesson was opened. Never completes it."""
    _ensure_row(conn, lesson_id, now)
    conn.commit()


def record_quiz(conn: sqlite3.Connection, lesson_id: str, points: int, total: int, now: datetime) -> bool:
    """Record a quiz attempt. Returns True when the theoretical knowledge is validated."""
    ok = passed(points, total)
    _ensure_row(conn, lesson_id, now)
    progress.record(conn, lesson_id, points, total, now)  # best score, kept as before
    conn.execute(
        "INSERT INTO learning_assessments (lesson_id, kind, score, total, passed, evaluator, taken_at, note) "
        "VALUES (?, 'QUIZ', ?, ?, ?, 'QCM automatique', ?, NULL)",
        (lesson_id, points, total, int(ok), _iso(now)),
    )
    if ok:
        conn.execute(
            "UPDATE learning_progress SET statut=?, theorie_validee=1, completed_at=COALESCE(completed_at, ?) "
            "WHERE lesson_id=?",
            (DONE, _iso(now), lesson_id),
        )
    else:
        conn.execute(
            "UPDATE learning_progress SET statut=CASE WHEN statut=? THEN statut ELSE ? END WHERE lesson_id=?",
            (DONE, IN_PROGRESS, lesson_id),
        )
    conn.commit()
    return ok


def record_practical(conn: sqlite3.Connection, lesson_id: str, score: int, total: int,
                     note: str, now: datetime) -> bool:
    """Record a practical evaluation made by the configured evaluator. Returns True if validated."""
    evaluator = audit.operator()
    if evaluator == audit.NOT_CONFIGURED:
        raise ValueError("évaluateur non configuré : définir FSSC_OPERATOR avant d'évaluer la pratique")
    ok = passed(score, total)
    _ensure_row(conn, lesson_id, now)
    conn.execute(
        "INSERT INTO learning_assessments (lesson_id, kind, score, total, passed, evaluator, taken_at, note) "
        "VALUES (?, 'PRATIQUE', ?, ?, ?, ?, ?, ?)",
        (lesson_id, score, total, int(ok), evaluator, _iso(now), note or None),
    )
    conn.execute(
        "UPDATE learning_progress SET pratique_statut=? WHERE lesson_id=?",
        (PRACTICE_VALID if ok else PRACTICE_NOT_VALID, lesson_id),
    )
    conn.commit()
    return ok


def lesson_states(conn: sqlite3.Connection) -> Dict[str, dict]:
    rows = conn.execute(
        "SELECT lesson_id, statut, theorie_validee, pratique_statut, best_score, total, last_at, completed_at "
        "FROM learning_progress"
    ).fetchall()
    return {
        r[0]: {"statut": r[1], "theorie": r[2], "pratique": r[3], "best": r[4], "total": r[5],
               "last_at": r[6], "completed_at": r[7]}
        for r in rows
    }


def history(conn: sqlite3.Connection, lesson_id: str) -> List[dict]:
    rows = conn.execute(
        "SELECT kind, score, total, passed, evaluator, taken_at, note FROM learning_assessments "
        "WHERE lesson_id=? ORDER BY id", (lesson_id,)
    ).fetchall()
    return [{"kind": r[0], "score": r[1], "total": r[2], "passed": bool(r[3]), "evaluator": r[4],
             "taken_at": r[5], "note": r[6]} for r in rows]


def recommendations(conn: sqlite3.Connection, lesson_ids: List[str]) -> List[Tuple[str, str]]:
    """One recommendation per lesson, from its state. Lessons are never completed by opening them."""
    states = lesson_states(conn)
    out = []
    for lesson_id in lesson_ids:
        state: Optional[dict] = states.get(lesson_id)
        if state is None:
            message = "à commencer"
        elif state["statut"] == OPEN:
            message = "à évaluer : quiz non passé"
        elif state["statut"] == IN_PROGRESS:
            message = "à revoir : seuil théorique non atteint"
        elif state["pratique"] == PRACTICE_NOT_VALID:
            message = "compétence pratique à retravailler"
        elif state["pratique"] == PRACTICE_NOT_ASSESSED:
            message = "compétence pratique non évaluée"
        else:
            message = "acquis"
        out.append((lesson_id, message))
    return out


def knowledge_gaps(conn: sqlite3.Connection) -> List[str]:
    """Lessons whose theoretical threshold is not reached (attempted, not validated)."""
    return [lid for lid, s in lesson_states(conn).items() if s["statut"] == IN_PROGRESS]


def lesson_ids() -> List[str]:
    return [lesson["id"] for lesson in content.LESSONS]
