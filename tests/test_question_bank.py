"""Phase E (migration 7) : banque de questions avec codes stables.

Vérifie que chaque question Python est stockée une fois, avec un code stable, que la notation
reste identique et que l'historique (évaluations et tentatives) n'est pas modifié.
"""

import json
import shutil
import sqlite3
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from fssc.core import migrations as mg
from fssc.learning import academy, competency as cp, content

NOW = datetime(2026, 12, 4, 9, 0, 0)


def _expected_questions():
    """(code, lesson, question) for every question in the Python bank, in lesson order."""
    out = []
    for lesson in content.LESSONS:  # legacy lessons (migration 7) and P2 lessons (migration 8)
        for position, question in enumerate(lesson["questions"], start=1):
            out.append((f"{lesson['id']}-q{position}", lesson["id"], question))
    return out


class QuestionBankTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="qbank_"))
        self.conn = sqlite3.connect(self.tmp / "v6.db")
        mg.migrate(self.conn, mg.MIGRATIONS[:6])
        # history written at version 6, as in the real database
        cp.record_quiz(self.conn, "s1-structure", 3, 3, NOW)
        academy.record_attempts(self.conn, "s1-structure", [(1, True, [2]), (2, False, [0])], NOW)
        self.before = self._history()

    def tearDown(self):
        self.conn.close()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _history(self):
        return {
            "assessments": self.conn.execute("SELECT * FROM learning_assessments ORDER BY id").fetchall(),
            "attempts": self.conn.execute("SELECT * FROM learning_attempts ORDER BY id").fetchall(),
            "progress": self.conn.execute(
                "SELECT lesson_id, best_score, total, statut, theorie_validee FROM learning_progress "
                "ORDER BY lesson_id").fetchall(),
        }

    def _rows(self):
        return self.conn.execute(
            "SELECT code, lesson_id, enonce, options, bonnes_reponses, explication, type, statut_verification "
            "FROM learning_questions ORDER BY code").fetchall()

    def test_migrations_seven_to_ten_are_applied(self):
        self.assertEqual(mg.migrate(self.conn), [7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23])
        self.assertEqual(mg.current_version(self.conn), 23)

    def test_all_python_questions_are_stored_once(self):
        mg.migrate(self.conn)
        self.assertEqual(len(self._rows()), len(_expected_questions()))
        self.assertEqual(len(self._rows()), 150)

    def test_codes_are_stable_unique_and_follow_the_lesson(self):
        mg.migrate(self.conn)
        codes = [r[0] for r in self._rows()]
        self.assertEqual(len(codes), len(set(codes)))
        self.assertEqual(set(codes), {code for code, _, _ in _expected_questions()})
        for code, lesson_id, _ in _expected_questions():
            self.assertTrue(code.startswith(lesson_id + "-q"))

    def test_text_options_answer_and_explanation_are_preserved(self):
        mg.migrate(self.conn)
        rows = {r[0]: r for r in self._rows()}
        for code, _, question in _expected_questions():
            row = rows[code]
            self.assertEqual(row[2], question["q"])
            self.assertEqual(json.loads(row[3]), question["options"])
            self.assertEqual(json.loads(row[4]), [question["bonne"]])
            self.assertEqual(row[5], question.get("explication", ""))
            self.assertEqual(row[6], "CHOIX")
            self.assertEqual(row[7], "EN_ATTENTE_REVUE")

    def test_grading_is_identical_for_every_stored_question(self):
        mg.migrate(self.conn)
        for code, _, row_question in [(r[0], r[1], None) for r in self._rows()]:
            row = self.conn.execute(
                "SELECT enonce, options, bonnes_reponses FROM learning_questions WHERE code=?", (code,)).fetchone()
            rebuilt = {"q": row[0], "options": json.loads(row[1]), "bonne": json.loads(row[2])[0]}
            self.assertTrue(academy.grade(rebuilt, [rebuilt["bonne"]]), code)
            self.assertFalse(academy.grade(rebuilt, []), code)
            for wrong in range(len(rebuilt["options"])):
                if wrong != rebuilt["bonne"]:
                    self.assertFalse(academy.grade(rebuilt, [wrong]), f"{code} option {wrong}")

    def test_history_is_not_modified_by_the_migration(self):
        mg.migrate(self.conn)
        self.assertEqual(self._history(), self.before)

    def test_migrations_seven_to_nine_run_only_once(self):
        mg.migrate(self.conn)
        self.assertEqual(mg.migrate(self.conn), [])
        self.assertEqual(len(self._rows()), 150)


if __name__ == "__main__":
    unittest.main()
