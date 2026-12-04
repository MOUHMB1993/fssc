"""Phase D : lacunes, erreurs répétées, progrès après révision et statistiques (valeurs réelles)."""

import shutil
import sqlite3
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from fssc.core import migrations as mg
from fssc.learning import academy as ac
from fssc.learning import analysis as an
from fssc.learning import competency as cp

D1 = datetime(2026, 12, 4, 9, 0, 0)
D2 = datetime(2026, 12, 5, 9, 0, 0)


class AnalysisTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="analysis_"))
        self.conn = sqlite3.connect(self.tmp / "a.db")
        mg.migrate(self.conn)

    def tearDown(self):
        self.conn.close()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _attempt(self, lesson, position, correct, when=D1):
        ac.record_attempts(self.conn, lesson, [(position, correct, [0])], when)

    def test_empty_history_gives_empty_analysis(self):
        self.assertIsNone(an.success_rate(self.conn))
        self.assertEqual(an.gap_lessons(self.conn), [])
        self.assertEqual(an.repeated_mistakes(self.conn), [])
        self.assertEqual(an.progress_over_time(self.conn), [])
        self.assertEqual(an.recommendations(self.conn)[0]["message"], "à commencer")

    def test_failed_theory_makes_a_gap_with_its_clauses(self):
        cp.record_quiz(self.conn, "s3-haccp", 0, 3, D1)
        self.assertEqual(an.gap_lessons(self.conn), ["s3-haccp"])
        self.assertEqual(an.clauses_to_revise(self.conn), ["8"])

    def test_repeated_mistake_is_listed_with_its_explanation(self):
        self._attempt("s3-haccp", 1, False)
        self._attempt("s3-haccp", 1, False, D2)
        self._attempt("s3-haccp", 2, True)
        items = an.repeated_mistakes(self.conn)
        self.assertEqual(len(items), 1)
        self.assertEqual((items[0]["lesson_id"], items[0]["position"], items[0]["wrong"], items[0]["total"]),
                         ("s3-haccp", 1, 2, 2))
        self.assertTrue(items[0]["explication"], "the explanation comes from the lesson content")
        self.assertIn("s3-haccp", an.gap_lessons(self.conn))

    def test_one_wrong_answer_is_not_a_repeated_mistake(self):
        self._attempt("s3-haccp", 1, False)
        self.assertEqual(an.repeated_mistakes(self.conn), [])

    def test_progress_after_revision_when_the_score_goes_up(self):
        cp.record_quiz(self.conn, "s1-structure", 1, 3, D1)
        cp.record_quiz(self.conn, "s1-structure", 3, 3, D2)
        improved = an.progress_after_revision(self.conn)
        self.assertEqual([i["lesson_id"] for i in improved], ["s1-structure"])
        self.assertTrue(improved[0]["validated_now"])
        self.assertEqual(an.gap_lessons(self.conn), [], "a passed theory is no longer a gap")

    def test_success_rate_counts_passed_quizzes(self):
        cp.record_quiz(self.conn, "s1-structure", 3, 3, D1)
        cp.record_quiz(self.conn, "s2-prp-prpo-ccp", 0, 3, D1)
        self.assertEqual(an.success_rate(self.conn), 0.5)

    def test_subjects_are_sorted_from_lowest_to_highest_rate(self):
        self._attempt("s1-structure", 1, True)
        self._attempt("s1-structure", 2, False)
        self._attempt("s3-haccp", 1, True)
        subjects = an.subject_success(self.conn)
        self.assertEqual([s["rate"] for s in subjects], sorted(s["rate"] for s in subjects))
        self.assertEqual(subjects[0]["module"], "Structure et approche processus (clauses 4 à 10)")
        self.assertEqual(subjects[0]["rate"], 0.5)

    def test_progress_over_time_is_grouped_by_day(self):
        cp.record_quiz(self.conn, "s1-structure", 3, 3, D1)
        cp.record_quiz(self.conn, "s2-prp-prpo-ccp", 0, 3, D1)
        cp.record_quiz(self.conn, "s3-haccp", 3, 3, D2)
        days = an.progress_over_time(self.conn)
        self.assertEqual(days, [
            {"date": "2026-12-04", "evaluations": 2, "reussies": 1},
            {"date": "2026-12-05", "evaluations": 1, "reussies": 1},
        ])

    def test_competency_development_keeps_the_order_of_attempts(self):
        cp.record_quiz(self.conn, "s1-structure", 1, 3, D1)
        cp.record_quiz(self.conn, "s1-structure", 2, 3, D2)
        scores = an.competency_development(self.conn)["s1-structure"]
        self.assertEqual([s["score"] for s in scores], [1, 2])

    def test_recommendations_put_gaps_first(self):
        cp.record_quiz(self.conn, "s3-haccp", 0, 3, D1)
        cp.open_lesson(self.conn, "s1-structure", D1)
        recs = an.recommendations(self.conn)
        self.assertEqual(recs[0]["lesson_id"], "s3-haccp")
        self.assertTrue(recs[0]["message"].startswith("à revoir"))
        messages = {r["lesson_id"]: r["message"] for r in recs}
        self.assertEqual(messages["s1-structure"], "à évaluer : quiz non passé")


if __name__ == "__main__":
    unittest.main()
