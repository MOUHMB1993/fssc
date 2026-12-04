"""Phase C : navigation, reprise, correction des types de questions et tentatives."""

import shutil
import sqlite3
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from fssc.core import migrations as mg
from fssc.learning import academy as ac
from fssc.learning import competency as cp
from fssc.learning import content

NOW = datetime(2026, 12, 4, 10, 0, 0)


class AcademyLogicTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="academy_c_"))
        self.conn = sqlite3.connect(self.tmp / "c.db")
        mg.migrate(self.conn)

    def tearDown(self):
        self.conn.close()
        shutil.rmtree(self.tmp, ignore_errors=True)

    # navigation and structure
    def test_every_existing_lesson_has_a_position_in_the_academy(self):
        order = [le["id"] for le in ac.lessons_in_order(self.conn)]
        self.assertEqual(sorted(order), sorted(cp.lesson_ids()))
        # path 1 (fundamentals) comes first, then path 2 (HACCP), then path 3 (ISO 22000)
        self.assertEqual(order[0], "fund-dangers")
        self.assertLess(order.index("s2-prp-prpo-ccp"), order.index("s1-structure"))

    def test_neighbours_follow_the_academy_order_and_stop_at_the_ends(self):
        order = [le["id"] for le in ac.lessons_in_order(self.conn)]
        self.assertEqual(ac.neighbours(self.conn, order[0]), (None, order[1]))
        self.assertEqual(ac.neighbours(self.conn, order[-1]), (order[-2], None))
        self.assertEqual(ac.neighbours(self.conn, "inconnue"), (None, None))

    def test_paths_list_lessons_under_their_modules(self):
        data = {p["id"]: p for p in ac.paths(self.conn)}
        self.assertEqual(len(data), 7)
        self.assertIn("fund-dangers", data["P1"]["lessons"])
        self.assertEqual(len(data["P1"]["lessons"]), 7)
        self.assertIn("s1-structure", data["P3"]["lessons"])
        all_lessons = [lid for p in data.values() for lid in p["lessons"]]
        self.assertEqual(sorted(all_lessons), sorted(cp.lesson_ids()))

    # resume and progress
    def test_opening_a_lesson_keeps_position_and_does_not_complete_it(self):
        ac.open_lesson_at(self.conn, "s3-haccp", NOW)
        self.assertEqual(ac.resume_lesson(self.conn), "s3-haccp")
        state = cp.lesson_states(self.conn)["s3-haccp"]
        self.assertEqual(state["statut"], "OUVERTE")
        self.assertEqual(state["theorie"], 0)

    def test_resume_points_to_the_most_recent_lesson(self):
        ac.open_lesson_at(self.conn, "s1-structure", NOW)
        ac.open_lesson_at(self.conn, "s2-prp-prpo-ccp", datetime(2026, 12, 4, 11, 0, 0))
        self.assertEqual(ac.resume_lesson(self.conn), "s2-prp-prpo-ccp")

    def test_no_position_when_nothing_was_opened(self):
        self.assertIsNone(ac.resume_lesson(self.conn))

    def test_path_progress_counts_states(self):
        cp.record_quiz(self.conn, "s1-structure", 3, 3, NOW)
        ac.open_lesson_at(self.conn, "s2-prp-prpo-ccp", NOW)
        cp.record_quiz(self.conn, "s3-haccp", 0, 3, NOW)
        counts = ac.path_progress(self.conn, ["s1-structure", "s2-prp-prpo-ccp", "s3-haccp", "s4-defense-fraude"])
        self.assertEqual(counts, {"terminees": 1, "en_cours": 1, "ouvertes": 1, "non_commencees": 1, "total": 4})

    # grading
    def test_single_choice_uses_the_stored_correct_index(self):
        question = {"q": "?", "options": ["a", "b", "c"], "bonne": 1}
        self.assertTrue(ac.grade(question, [1]))
        self.assertFalse(ac.grade(question, [0]))
        self.assertFalse(ac.grade(question, []))
        self.assertFalse(ac.grade(question, [0, 1]), "one answer only for a single-choice question")

    def test_multiple_answer_needs_all_and_only_the_correct_options(self):
        question = {"type": "MULTIPLE", "q": "?", "options": ["a", "b", "c", "d"], "bonnes": [0, 2]}
        self.assertTrue(ac.grade(question, [2, 0]))
        self.assertFalse(ac.grade(question, [0]))
        self.assertFalse(ac.grade(question, [0, 1, 2]))

    def test_true_false_and_scenario_are_graded_as_single_choice(self):
        vf = {"type": "VRAI_FAUX", "q": "?", "options": ["Vrai", "Faux"], "bonnes": [1]}
        self.assertTrue(ac.grade(vf, [1]))
        sc = {"type": "SCENARIO", "q": "?", "options": ["a", "b"], "bonnes": [0]}
        self.assertTrue(ac.grade(sc, [0]))

    def test_existing_questions_still_grade_like_before(self):
        for lesson in content.LESSONS:
            for question in lesson["questions"]:
                self.assertTrue(ac.grade(question, [question["bonne"]]), question["q"])

    # attempts
    def test_attempts_are_stored_per_question_and_are_append_only(self):
        ac.record_attempts(self.conn, "s1-structure", [(1, True, [2]), (2, False, [0, 1])], NOW)
        rows = self.conn.execute(
            "SELECT question_id, reponse, correcte FROM learning_attempts ORDER BY id").fetchall()
        self.assertEqual(rows, [(1, "2", 1), (2, "0,1", 0)])
        with self.assertRaises(sqlite3.IntegrityError):
            self.conn.execute("DELETE FROM learning_attempts")

    def test_recent_assessments_are_newest_first(self):
        cp.record_quiz(self.conn, "s1-structure", 3, 3, NOW)
        cp.record_quiz(self.conn, "s2-prp-prpo-ccp", 0, 3, datetime(2026, 12, 4, 12, 0, 0))
        recent = ac.recent_assessments(self.conn, limit=5)
        self.assertEqual([r["lesson_id"] for r in recent], ["s2-prp-prpo-ccp", "s1-structure"])
        self.assertFalse(recent[0]["passed"])


if __name__ == "__main__":
    unittest.main()
