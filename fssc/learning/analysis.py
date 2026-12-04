"""Analyse des lacunes et statistiques de la formation (phase D).

Toutes les valeurs viennent des tentatives (learning_attempts) et des évaluations
(learning_assessments). Rien n'est estimé ni inventé. Les listes sont triées sans seuil
de classement : aucun seuil de « fort » ou « faible » n'est imposé ici.
"""

import sqlite3
from collections import defaultdict
from typing import Dict, List, Optional

from fssc.learning import academy as ac
from fssc.learning import competency, content

_CONTENT = {lesson["id"]: lesson for lesson in content.LESSONS}


def _question_source(lesson_id: str, position: int) -> Optional[dict]:
    lesson = _CONTENT.get(lesson_id)
    if lesson is None or not (1 <= position <= len(lesson["questions"])):
        return None
    return lesson["questions"][position - 1]


def question_stats(conn: sqlite3.Connection) -> List[dict]:
    """Per lesson and question position: attempts, wrong answers and the reference of the question."""
    rows = conn.execute(
        "SELECT lesson_id, question_id, correcte FROM learning_attempts WHERE question_id IS NOT NULL"
    ).fetchall()
    counts: Dict[tuple, Dict[str, int]] = defaultdict(lambda: {"total": 0, "wrong": 0})
    for lesson_id, position, correct in rows:
        counts[(lesson_id, position)]["total"] += 1
        if not correct:
            counts[(lesson_id, position)]["wrong"] += 1
    out = []
    for (lesson_id, position), c in counts.items():
        source = _question_source(lesson_id, position)
        lesson = _CONTENT.get(lesson_id, {})
        out.append({
            "lesson_id": lesson_id, "position": position, "total": c["total"], "wrong": c["wrong"],
            "question": source["q"] if source else None,
            "explication": source.get("explication", "") if source else "",
            "clauses": lesson.get("clauses", []),
        })
    return out


def repeated_mistakes(conn: sqlite3.Connection, min_wrong: int = 2) -> List[dict]:
    """Questions answered wrongly at least `min_wrong` times, most frequent first."""
    items = [s for s in question_stats(conn) if s["wrong"] >= min_wrong]
    return sorted(items, key=lambda s: (-s["wrong"], s["lesson_id"], s["position"]))


def gap_lessons(conn: sqlite3.Connection) -> List[str]:
    """Lessons with a knowledge gap: theory threshold not reached, or a repeated mistake."""
    states = competency.lesson_states(conn)
    gaps = {lid for lid, s in states.items() if s["statut"] == competency.IN_PROGRESS}
    gaps.update(m["lesson_id"] for m in repeated_mistakes(conn))
    order = [le["id"] for le in ac.lessons_in_order(conn)]
    return [lid for lid in order if lid in gaps]


def clauses_to_revise(conn: sqlite3.Connection) -> List[str]:
    """Clauses cited by the gap lessons, in order of first appearance."""
    seen: List[str] = []
    for lesson_id in gap_lessons(conn):
        for clause in _CONTENT.get(lesson_id, {}).get("clauses", []):
            if clause not in seen:
                seen.append(clause)
    return seen


def progress_after_revision(conn: sqlite3.Connection) -> List[dict]:
    """Lessons whose quiz score went up between the first and the latest attempt."""
    rows = conn.execute(
        "SELECT lesson_id, score, total, passed, taken_at FROM learning_assessments "
        "WHERE kind='QUIZ' ORDER BY id").fetchall()
    by_lesson: Dict[str, list] = defaultdict(list)
    for lesson_id, score, total, passed, taken_at in rows:
        by_lesson[lesson_id].append({"score": score, "total": total, "passed": bool(passed), "at": taken_at})
    out = []
    for lesson_id, attempts in by_lesson.items():
        if len(attempts) < 2:
            continue
        first, last = attempts[0], attempts[-1]
        if last["score"] * first["total"] > first["score"] * last["total"]:
            out.append({"lesson_id": lesson_id, "first": first, "last": last,
                        "validated_now": last["passed"]})
    return out


def success_rate(conn: sqlite3.Connection) -> Optional[float]:
    """Share of quiz assessments that reached the threshold, or None without any quiz."""
    row = conn.execute(
        "SELECT COUNT(*), SUM(passed) FROM learning_assessments WHERE kind='QUIZ'").fetchone()
    total, passed = row[0], row[1] or 0
    return None if not total else passed / total


def subject_success(conn: sqlite3.Connection) -> List[dict]:
    """Share of correct answers per module, from the question attempts. Sorted from lowest to highest."""
    modules = {le["id"]: le["module"] for le in ac.lessons_in_order(conn)}
    rows = conn.execute("SELECT lesson_id, correcte FROM learning_attempts").fetchall()
    totals: Dict[str, Dict[str, int]] = defaultdict(lambda: {"total": 0, "correct": 0})
    for lesson_id, correct in rows:
        module = modules.get(lesson_id, "module inconnu")
        totals[module]["total"] += 1
        totals[module]["correct"] += int(correct)
    out = [{"module": m, "total": t["total"], "correct": t["correct"],
            "rate": t["correct"] / t["total"]} for m, t in totals.items()]
    return sorted(out, key=lambda s: (s["rate"], s["module"]))


def progress_over_time(conn: sqlite3.Connection) -> List[dict]:
    """Quiz assessments per day, with the number that were passed."""
    rows = conn.execute(
        "SELECT substr(taken_at, 1, 10), COUNT(*), SUM(passed) FROM learning_assessments "
        "WHERE kind='QUIZ' GROUP BY substr(taken_at, 1, 10) ORDER BY substr(taken_at, 1, 10)").fetchall()
    return [{"date": d, "evaluations": n, "reussies": r or 0} for d, n, r in rows]


def competency_development(conn: sqlite3.Connection) -> Dict[str, List[dict]]:
    """Quiz scores of each lesson in the order they were taken."""
    rows = conn.execute(
        "SELECT lesson_id, score, total, passed, taken_at FROM learning_assessments "
        "WHERE kind='QUIZ' ORDER BY id").fetchall()
    out: Dict[str, List[dict]] = defaultdict(list)
    for lesson_id, score, total, passed, taken_at in rows:
        out[lesson_id].append({"score": score, "total": total, "passed": bool(passed), "at": taken_at})
    return dict(out)


def recommendations(conn: sqlite3.Connection) -> List[dict]:
    """Personalised next steps, from the real history. Gaps first, then lessons not started."""
    states = competency.lesson_states(conn)
    gaps = set(gap_lessons(conn))
    out = []
    for le in ac.lessons_in_order(conn):
        lesson_id = le["id"]
        state = states.get(lesson_id)
        clauses = _CONTENT.get(lesson_id, {}).get("clauses", [])
        if lesson_id in gaps:
            out.append({"lesson_id": lesson_id, "priority": 1,
                        "message": f"à revoir : {', '.join(clauses) or 'clauses non renseignées'}"})
        elif state is None:
            out.append({"lesson_id": lesson_id, "priority": 2, "message": "à commencer"})
        elif state["statut"] == competency.OPEN:
            out.append({"lesson_id": lesson_id, "priority": 2, "message": "à évaluer : quiz non passé"})
        elif state["pratique"] == competency.PRACTICE_NOT_ASSESSED:
            out.append({"lesson_id": lesson_id, "priority": 3, "message": "compétence pratique non évaluée"})
    return sorted(out, key=lambda r: r["priority"])
