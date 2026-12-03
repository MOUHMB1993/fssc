"""Phase 5 : progression, évaluations et compétences théorique et pratique séparées."""

import os
import shutil
import sqlite3
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from fssc.core import migrations as mg
from fssc.learning import competency as cp

NOW = datetime(2026, 12, 3, 10, 0, 0)


class CompetencyTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="comp_test_"))
        self.conn = sqlite3.connect(self.tmp / "learn.db")
        mg.migrate(self.conn)
        os.environ["FSSC_OPERATOR"] = "Évaluateur qualité"

    def tearDown(self):
        os.environ.pop("FSSC_OPERATOR", None)
        self.conn.close()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _state(self, lesson):
        return cp.lesson_states(self.conn)[lesson]

    def test_opening_a_lesson_does_not_complete_it(self):
        cp.open_lesson(self.conn, "s1", NOW)
        state = self._state("s1")
        self.assertEqual(state["statut"], "OUVERTE")
        self.assertEqual(state["theorie"], 0)
        self.assertEqual(state["pratique"], "NON_EVALUEE")

    def test_failed_quiz_keeps_lesson_in_progress_and_is_recorded(self):
        cp.open_lesson(self.conn, "s1", NOW)
        ok = cp.record_quiz(self.conn, "s1", 1, 3, NOW)
        self.assertFalse(ok)
        self.assertEqual(self._state("s1")["statut"], "EN_COURS")
        history = cp.history(self.conn, "s1")
        self.assertEqual(len(history), 1)
        self.assertEqual((history[0]["kind"], history[0]["passed"]), ("QUIZ", 0))

    def test_passing_quiz_completes_theory_only(self):
        cp.open_lesson(self.conn, "s1", NOW)
        self.assertTrue(cp.record_quiz(self.conn, "s1", 2, 3, NOW))
        state = self._state("s1")
        self.assertEqual(state["statut"], "TERMINEE")
        self.assertEqual(state["theorie"], 1)
        self.assertEqual(state["pratique"], "NON_EVALUEE", "practical competence is tracked separately")

    def test_practical_result_is_recorded_separately_from_theory(self):
        cp.record_quiz(self.conn, "s1", 3, 3, NOW)
        cp.record_practical(self.conn, "s1", 1, 4, "ne contrôle pas les tamis", NOW)
        state = self._state("s1")
        self.assertEqual(state["statut"], "TERMINEE")
        self.assertEqual(state["pratique"], "NON_VALIDEE")
        cp.record_practical(self.conn, "s1", 3, 4, "", NOW)
        self.assertEqual(self._state("s1")["pratique"], "VALIDEE")
        self.assertEqual(len(cp.history(self.conn, "s1")), 3)

    def test_practical_evaluation_needs_a_configured_evaluator(self):
        os.environ.pop("FSSC_OPERATOR", None)
        with self.assertRaises(ValueError):
            cp.record_practical(self.conn, "s1", 3, 4, "", NOW)

    def test_assessment_history_cannot_be_altered(self):
        cp.record_quiz(self.conn, "s1", 3, 3, NOW)
        with self.assertRaises(sqlite3.IntegrityError):
            self.conn.execute("UPDATE learning_assessments SET passed=0")
        with self.assertRaises(sqlite3.IntegrityError):
            self.conn.execute("DELETE FROM learning_assessments")

    def test_recommendations_follow_the_state(self):
        cp.open_lesson(self.conn, "s2", NOW)
        cp.record_quiz(self.conn, "s3", 0, 3, NOW)
        cp.record_quiz(self.conn, "s4", 3, 3, NOW)
        recs = dict(cp.recommendations(self.conn, ["s1", "s2", "s3", "s4"]))
        self.assertEqual(recs["s1"], "à commencer")
        self.assertEqual(recs["s2"], "à évaluer : quiz non passé")
        self.assertEqual(recs["s3"], "à revoir : seuil théorique non atteint")
        self.assertEqual(recs["s4"], "compétence pratique non évaluée")

    def test_theory_pass_rule_is_two_thirds(self):
        self.assertTrue(cp.passed(2, 3))
        self.assertFalse(cp.passed(1, 3))


class MigrationFourTest(unittest.TestCase):
    def test_existing_scores_are_kept_and_back_filled(self):
        tmp = Path(tempfile.mkdtemp(prefix="mig4_"))
        try:
            conn = sqlite3.connect(tmp / "old.db")
            conn.executescript("""CREATE TABLE learning_progress (
                lesson_id TEXT PRIMARY KEY, best_score INTEGER NOT NULL,
                total INTEGER NOT NULL, last_at TEXT NOT NULL);
                INSERT INTO learning_progress VALUES ('s1', 2, 3, '2026-12-01T09:00:00');
                INSERT INTO learning_progress VALUES ('s2', 1, 3, '2026-12-02T09:00:00');""")
            conn.commit()
            # run only the migrations that precede 4 by marking version 3 as already applied
            conn.execute("PRAGMA user_version = 3")
            mg.migrate(conn)
            rows = {r[0]: r[1:] for r in conn.execute(
                "SELECT lesson_id, best_score, statut, theorie_validee FROM learning_progress")}
            self.assertEqual(rows["s1"], (2, "TERMINEE", 1))
            self.assertEqual(rows["s2"], (1, "EN_COURS", 0))
            history = conn.execute("SELECT COUNT(*) FROM learning_assessments").fetchone()[0]
            self.assertEqual(history, 2)
            conn.close()
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
