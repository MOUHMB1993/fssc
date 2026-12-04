"""Phase B : architecture de l'académie (migration 5) et règle de réussite configurable."""

import shutil
import sqlite3
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from fssc.core import migrations as mg
from fssc.learning import competency as cp
from fssc.learning import content, policy

NOW = datetime(2026, 12, 4, 9, 0, 0)


def _v4_database(folder: Path) -> sqlite3.Connection:
    """A database at version 4, with learning progress and history, as in the real data/fssc.db."""
    conn = sqlite3.connect(folder / "v4.db")
    mg.migrate(conn, mg.MIGRATIONS[:4])
    cp.record_quiz(conn, "s1-structure", 3, 3, NOW)
    cp.record_quiz(conn, "s2-prp-prpo-ccp", 1, 3, NOW)
    return conn


def _snapshot(conn: sqlite3.Connection) -> dict:
    return {
        # only the columns that existed at version 4: the new nullable column is not part of the comparison
        "progress": conn.execute(
            "SELECT lesson_id, best_score, total, last_at, statut, opened_at, completed_at, "
            "theorie_validee, pratique_statut FROM learning_progress ORDER BY lesson_id").fetchall(),
        "assessments": conn.execute("SELECT * FROM learning_assessments ORDER BY id").fetchall(),
    }


class AcademyMigrationTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="academy_"))
        self.conn = _v4_database(self.tmp)
        self.before = _snapshot(self.conn)

    def tearDown(self):
        self.conn.close()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_migration_five_adds_structure_and_keeps_existing_records(self):
        applied = mg.migrate(self.conn)
        self.assertEqual(applied, [5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23])
        self.assertEqual(mg.current_version(self.conn), 23)
        self.assertEqual(_snapshot(self.conn), self.before, "progress and history must not change")

    def test_all_existing_lessons_are_placed_and_pending_review(self):
        mg.migrate(self.conn)
        ids = {r[0] for r in self.conn.execute("SELECT id FROM learning_lessons")}
        self.assertEqual(ids, set(cp.lesson_ids()))
        self.assertEqual(len(ids), len(content.LESSONS))
        statuses = {r[0] for r in self.conn.execute("SELECT statut_verification FROM learning_lessons")}
        self.assertEqual(statuses, {"EN_ATTENTE_REVUE"})
        orphan = self.conn.execute(
            "SELECT COUNT(*) FROM learning_lessons WHERE module_id NOT IN (SELECT id FROM learning_modules)"
        ).fetchone()[0]
        self.assertEqual(orphan, 0)

    def test_seven_paths_and_their_modules(self):
        mg.migrate(self.conn)
        paths = self.conn.execute("SELECT id, statut FROM learning_paths ORDER BY ordre").fetchall()
        self.assertEqual([p[0] for p in paths], ["P1", "P2", "P3", "P4", "P5", "P6", "P7"])
        empty = {p[0] for p in paths if p[1] == "A_CONSTRUIRE"}
        self.assertEqual(empty, set(), "no path still to build: P1 (migration 9) and P5 (migration 12) are EN_COURS")

    def test_assessment_history_stays_immutable_after_migration(self):
        mg.migrate(self.conn)
        with self.assertRaises(sqlite3.IntegrityError):
            self.conn.execute("UPDATE learning_assessments SET passed=0")
        with self.assertRaises(sqlite3.IntegrityError):
            self.conn.execute("DELETE FROM learning_assessments")

    def test_attempts_table_is_append_only(self):
        mg.migrate(self.conn)
        self.conn.execute(
            "INSERT INTO learning_attempts (lesson_id, question_id, reponse, correcte, taken_at) "
            "VALUES ('s1-structure', NULL, 'A', 1, ?)", (NOW.isoformat(),))
        with self.assertRaises(sqlite3.IntegrityError):
            self.conn.execute("UPDATE learning_attempts SET correcte=0")
        with self.assertRaises(sqlite3.IntegrityError):
            self.conn.execute("DELETE FROM learning_attempts")

    def test_rollback_removes_only_version_five_additions(self):
        mg.migrate(self.conn)
        mg.rollback_v5(self.conn)
        self.assertEqual(mg.current_version(self.conn), 4)
        self.assertEqual(_snapshot(self.conn), self.before)
        tables = {r[0] for r in self.conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        for name in ("learning_paths", "learning_modules", "learning_lessons",
                     "learning_questions", "learning_attempts"):
            self.assertNotIn(name, tables)
        columns = {r[1] for r in self.conn.execute("PRAGMA table_info(learning_progress)")}
        self.assertNotIn("derniere_position", columns)

    def test_migration_can_be_reapplied_after_rollback(self):
        mg.migrate(self.conn)
        mg.rollback_v5(self.conn)
        self.assertEqual(mg.migrate(self.conn), [5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23])
        self.assertEqual(_snapshot(self.conn), self.before)


class PolicyTest(unittest.TestCase):
    def test_threshold_is_two_thirds_and_documented(self):
        self.assertEqual((policy.THEORY_PASS_NUMERATOR, policy.THEORY_PASS_DENOMINATOR), (2, 3))
        self.assertEqual(policy.THRESHOLD_VALIDATED_ON, "2026-12-04")

    def test_competency_uses_the_policy(self):
        self.assertTrue(cp.passed(2, 3))
        self.assertTrue(cp.passed(4, 6))
        self.assertFalse(cp.passed(1, 3))
        self.assertFalse(cp.passed(0, 0))


if __name__ == "__main__":
    unittest.main()
