import sqlite3
import unittest
from datetime import datetime

from fssc.learning import content, progress


class LessonContentTest(unittest.TestCase):
    def test_every_lesson_has_objectives_clauses_and_questions(self):
        for lesson in content.LESSONS:
            self.assertTrue(lesson["objectifs"], lesson["id"])
            # ISO/FSSC lessons cite clauses from the database; P2 lessons cite the Codex with source_page
            self.assertTrue(lesson["clauses"] or lesson.get("source_page"), lesson["id"])
            self.assertGreaterEqual(len(lesson["questions"]), 3, lesson["id"])

    def test_answers_point_to_existing_options(self):
        for lesson in content.LESSONS:
            for q in lesson["questions"]:
                self.assertGreaterEqual(len(q["options"]), 2, q["q"])
                self.assertTrue(0 <= q["bonne"] < len(q["options"]), q["q"])
                self.assertTrue(q["explication"], q["q"])

    def test_lesson_ids_are_unique(self):
        ids = [lesson["id"] for lesson in content.LESSONS]
        self.assertEqual(len(ids), len(set(ids)))


class ProgressTest(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        progress.init_schema(self.db)
        self.questions = [{"q": "a", "options": ["x", "y"], "bonne": 1, "explication": ""},
                          {"q": "b", "options": ["x", "y"], "bonne": 0, "explication": ""}]

    def tearDown(self):
        self.db.close()

    def test_score_counts_right_answers(self):
        self.assertEqual(progress.score(self.questions, {0: 1, 1: 1}), 1)
        self.assertEqual(progress.score(self.questions, {0: 1, 1: 0}), 2)

    def test_best_score_is_kept(self):
        now = datetime(2026, 12, 3, 10, 0)
        progress.record(self.db, "s1", 2, 3, now)
        progress.record(self.db, "s1", 1, 3, now)
        self.assertEqual(progress.all_scores(self.db)["s1"], (2, 3))

    def test_latest_total_is_stored(self):
        now = datetime(2026, 12, 3, 10, 0)
        progress.record(self.db, "s1", 2, 3, now)
        progress.record(self.db, "s1", 3, 4, now)
        self.assertEqual(progress.all_scores(self.db)["s1"], (3, 4))


if __name__ == "__main__":
    unittest.main()
