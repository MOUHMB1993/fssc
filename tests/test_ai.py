import os
import shutil
import sqlite3
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest import mock

from fssc.ai import budget, client, retrieval
from fssc.index import store


class RetrievalTest(unittest.TestCase):
    def setUp(self):
        self._tmp = Path(tempfile.mkdtemp())
        self.db = sqlite3.connect(str(self._tmp / "t.db"))
        store.init_db(self.db)
        self.db.execute("INSERT INTO passages (text, rel_path, location) VALUES (?, ?, ?)",
                        ("La revue de direction est tenue chaque année.", "4-management\\revue.pdf", "page 2"))
        self.db.execute("INSERT INTO passages (text, rel_path, location) VALUES (?, ?, ?)",
                        ("Les cadenas de la réserve sont vérifiés.", "food\\cadenas.pdf", "page 1"))
        self.db.commit()

    def tearDown(self):
        self.db.close()
        shutil.rmtree(self._tmp, ignore_errors=True)

    def test_returns_citation_for_each_passage(self):
        hits = retrieval.retrieve(self.db, "revue de direction")
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].citation, "4-management\\revue.pdf — page 2")

    def test_empty_question_returns_nothing(self):
        self.assertEqual(retrieval.retrieve(self.db, "a"), [])

    def test_excerpt_is_truncated(self):
        long_text = "revue " * 500
        self.db.execute("INSERT INTO passages (text, rel_path, location) VALUES (?, ?, ?)",
                        (long_text, "long.pdf", "page 9"))
        self.db.commit()
        hits = retrieval.retrieve(self.db, "revue")
        self.assertTrue(all(len(h.text) <= retrieval.MAX_CHARS_PER_PASSAGE for h in hits))


class BudgetTest(unittest.TestCase):
    def setUp(self):
        self._tmp = Path(tempfile.mkdtemp())
        self.db = sqlite3.connect(str(self._tmp / "t.db"))
        budget.init_schema(self.db)
        self.now = datetime(2026, 12, 3, 10, 0)

    def tearDown(self):
        self.db.close()
        shutil.rmtree(self._tmp, ignore_errors=True)

    def test_estimate_is_positive_and_grows_with_text(self):
        self.assertGreaterEqual(budget.estimate_tokens(""), 1)
        self.assertGreater(budget.estimate_tokens("x" * 700), budget.estimate_tokens("x" * 70))

    def test_cost_uses_price_per_million_tokens(self):
        cost = budget.cost_usd("claude-haiku-5-5", 1_000_000, 1_000_000)
        self.assertAlmostEqual(cost, 1.0 + 5.0)

    def test_cap_blocks_when_spending_would_exceed(self):
        budget.record(self.db, "claude-haiku-5-5", 0, 0, "test", self.now)
        self.db.execute("UPDATE api_usage SET cost_usd = 9.9")
        self.db.commit()
        self.assertTrue(budget.can_spend(self.db, 0.05, self.now))
        self.assertFalse(budget.can_spend(self.db, 0.2, self.now))

    def test_usage_of_other_months_is_not_counted(self):
        budget.record(self.db, "claude-haiku-5-5", 1000, 1000, "test", datetime(2026, 11, 1))
        self.assertEqual(budget.spent_this_month(self.db, self.now), 0.0)


class ClientTest(unittest.TestCase):
    def test_missing_key_raises_before_any_network_call(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            with mock.patch("urllib.request.urlopen") as opened:
                with self.assertRaises(client.NoApiKey):
                    client.ask("claude-haiku-5-5", "sys", "question")
                opened.assert_not_called()

    def test_reads_text_and_usage_from_response(self):
        fake_body = b'{"content":[{"type":"text","text":"Reponse"}],"usage":{"input_tokens":12,"output_tokens":3}}'
        fake_resp = mock.MagicMock()
        fake_resp.read.return_value = fake_body
        fake_resp.__enter__.return_value = fake_resp
        with mock.patch("urllib.request.urlopen", return_value=fake_resp):
            out = client.ask("claude-haiku-5-5", "sys", "question", api_key="test-key")
        self.assertEqual(out["text"], "Reponse")
        self.assertEqual((out["input_tokens"], out["output_tokens"]), (12, 3))


if __name__ == "__main__":
    unittest.main()
