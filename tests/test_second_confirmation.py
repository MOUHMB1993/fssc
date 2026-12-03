import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path

from fssc.evidence import registry as reg


class SecondConfirmationTest(unittest.TestCase):
    def setUp(self):
        self._tmp = Path(tempfile.mkdtemp())
        self.db = sqlite3.connect(str(self._tmp / "t.db"))
        self.db.execute("CREATE TABLE clauses (referentiel TEXT, numero TEXT, titre TEXT)")
        reg.init_schema(self.db)
        self.link = reg.propose_link(self.db, "ISO 22000:2018", "10.1", "doc.xlsx", "feuille 1")

    def tearDown(self):
        self.db.close()
        shutil.rmtree(self._tmp, ignore_errors=True)

    def test_proposed_link_cannot_be_second_confirmed(self):
        with self.assertRaises(ValueError):
            reg.second_confirm(self.db, self.link)

    def test_second_confirmation_removes_it_from_pending_list(self):
        reg.confirm_link(self.db, self.link, "2025-12-03", "document", "")
        self.assertEqual([p["id"] for p in reg.pending_second_confirmation(self.db)], [self.link])
        reg.second_confirm(self.db, self.link)
        self.assertEqual(reg.pending_second_confirmation(self.db), [])

    def test_reconfirming_resets_second_confirmation(self):
        reg.confirm_link(self.db, self.link, "2025-12-03", "document", "")
        reg.second_confirm(self.db, self.link)
        reg.confirm_link(self.db, self.link, "2025-12-03", "document", "corrigé")
        self.assertEqual([p["id"] for p in reg.pending_second_confirmation(self.db)], [self.link])

    def test_init_schema_is_idempotent(self):
        reg.init_schema(self.db)
        reg.init_schema(self.db)
        cols = [r[1] for r in self.db.execute("PRAGMA table_info(evidence_links)")]
        self.assertEqual(cols.count("second_confirme_le"), 1)


if __name__ == "__main__":
    unittest.main()
