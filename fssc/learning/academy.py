"""Académie de formation : parcours, navigation, reprise, correction et tentatives.

Règles :
- Ouvrir une leçon ne la termine jamais (voir competency.py). Elle enregistre seulement la position.
- Une tentative par question est enregistrée dans learning_attempts (ajout seul, non modifiable).
- Le contenu (textes, questions) vient de content.py ; la structure (parcours, modules, leçons)
  vient des tables de la migration 5. Aucun contenu n'est généré ici.
"""

import sqlite3
from datetime import datetime
from typing import Dict, List, Optional, Sequence, Tuple

from fssc.learning import competency

QUESTION_TYPES = ("CHOIX", "MULTIPLE", "VRAI_FAUX", "SCENARIO")
LEVELS = ("DEBUTANT", "INTERMEDIAIRE", "AVANCE", "EXPERT")


def _iso(now: datetime) -> str:
    return now.isoformat(timespec="seconds")


def normalize_question(question: dict) -> dict:
    """Return a question with its type and the set of correct answers.

    Existing questions have a single correct answer ('bonne'). Other types use 'bonnes' (a list).
    """
    if "bonnes" in question:
        bonnes = frozenset(question["bonnes"])
    else:
        bonnes = frozenset({question["bonne"]})
    return {
        "type": question.get("type", "CHOIX"),
        "q": question["q"],
        "options": list(question["options"]),
        "bonnes": bonnes,
        "explication": question.get("explication", ""),
        "reference": question.get("reference"),
    }


def grade(question: dict, chosen: Sequence[int]) -> bool:
    """True when the chosen options are exactly the correct ones.

    A multiple-answer question needs every correct option and no wrong one. The other types need
    exactly one chosen option that is correct.
    """
    normalized = normalize_question(question)
    picked = frozenset(chosen)
    if not picked:
        return False
    if normalized["type"] == "MULTIPLE":
        return picked == normalized["bonnes"]
    return len(picked) == 1 and picked == normalized["bonnes"]


def lessons_in_order(conn: sqlite3.Connection) -> List[dict]:
    rows = conn.execute(
        """SELECT l.id, l.titre, l.ordre, m.id, m.titre, m.ordre, p.id, p.titre, p.ordre
           FROM learning_lessons l
           JOIN learning_modules m ON m.id = l.module_id
           JOIN learning_paths p ON p.id = m.path_id
           ORDER BY p.ordre, m.ordre, l.ordre"""
    ).fetchall()
    return [{"id": r[0], "titre": r[1], "module_id": r[3], "module": r[4],
             "path_id": r[6], "path": r[7]} for r in rows]


def neighbours(conn: sqlite3.Connection, lesson_id: str) -> Tuple[Optional[str], Optional[str]]:
    """Previous and next lesson in the academy order (None at either end)."""
    order = [lesson["id"] for lesson in lessons_in_order(conn)]
    if lesson_id not in order:
        return None, None
    index = order.index(lesson_id)
    previous = order[index - 1] if index > 0 else None
    following = order[index + 1] if index + 1 < len(order) else None
    return previous, following


def paths(conn: sqlite3.Connection) -> List[dict]:
    """Learning paths with their modules and lessons, in academy order."""
    path_rows = conn.execute("SELECT id, titre, statut FROM learning_paths ORDER BY ordre").fetchall()
    module_rows = conn.execute(
        "SELECT id, path_id, titre FROM learning_modules ORDER BY path_id, ordre").fetchall()
    lessons = lessons_in_order(conn)
    out = []
    for path_id, titre, statut in path_rows:
        modules = []
        for mid, pid, mtitre in module_rows:
            if pid != path_id:
                continue
            modules.append({"id": mid, "titre": mtitre,
                            "lessons": [le["id"] for le in lessons if le["module_id"] == mid]})
        out.append({"id": path_id, "titre": titre, "statut": statut, "modules": modules,
                    "lessons": [le["id"] for le in lessons if le["path_id"] == path_id]})
    return out


def path_progress(conn: sqlite3.Connection, lesson_ids: List[str]) -> Dict[str, int]:
    """Counts of lessons by state, for a list of lesson ids (empty lists give zeros)."""
    states = competency.lesson_states(conn)
    counts = {"terminees": 0, "en_cours": 0, "ouvertes": 0, "non_commencees": 0, "total": len(lesson_ids)}
    for lesson_id in lesson_ids:
        state = states.get(lesson_id)
        if state is None:
            counts["non_commencees"] += 1
        elif state["statut"] == competency.DONE:
            counts["terminees"] += 1
        elif state["statut"] == competency.IN_PROGRESS:
            counts["en_cours"] += 1
        else:
            counts["ouvertes"] += 1
    return counts


def open_lesson_at(conn: sqlite3.Connection, lesson_id: str, now: datetime) -> None:
    """Open a lesson and remember the position. Never completes it."""
    competency.open_lesson(conn, lesson_id, now)
    conn.execute("UPDATE learning_progress SET derniere_position=?, last_at=? WHERE lesson_id=?",
                 (lesson_id, _iso(now), lesson_id))
    conn.commit()


def resume_lesson(conn: sqlite3.Connection) -> Optional[str]:
    """The lesson where the learner stopped last, or None."""
    row = conn.execute(
        "SELECT derniere_position FROM learning_progress WHERE derniere_position IS NOT NULL "
        "ORDER BY last_at DESC LIMIT 1").fetchone()
    return row[0] if row else None


def record_attempts(conn: sqlite3.Connection, lesson_id: str,
                    results: List[Tuple[int, bool, Sequence[int]]], now: datetime) -> None:
    """Store one attempt per question. question_id is the question's position in the lesson (1-based),
    until the question bank (phase E) gives each question its own id."""
    conn.executemany(
        "INSERT INTO learning_attempts (lesson_id, question_id, reponse, correcte, taken_at) "
        "VALUES (?, ?, ?, ?, ?)",
        [(lesson_id, position, ",".join(str(i) for i in sorted(chosen)), int(correct), _iso(now))
         for position, correct, chosen in results],
    )
    conn.commit()


def recent_assessments(conn: sqlite3.Connection, limit: int = 10) -> List[dict]:
    rows = conn.execute(
        "SELECT lesson_id, kind, score, total, passed, evaluator, taken_at FROM learning_assessments "
        "ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    return [{"lesson_id": r[0], "kind": r[1], "score": r[2], "total": r[3], "passed": bool(r[4]),
             "evaluator": r[5], "taken_at": r[6]} for r in rows]
