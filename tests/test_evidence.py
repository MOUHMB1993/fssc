import shutil
import sqlite3
import tempfile
import unittest
from datetime import date
from pathlib import Path

from fssc.evidence import registry as reg


CSV_TEXT = (
    "année audit;référentiel;clause;constat;gravité;source;clôture / remarque;statut\n"
    "2024;ISO/TS 22002-1:2009;11.5;Nettoyage mal maîtrisé;Minor;GP 4160 CAR 2024;Aucune preuve;OUVERT - preuve manquante\n"
    "2025;ISO 22000:2018;9.3.2;Hygiène non documentée;Minor;GP 4160 CAR 2025;Date limite;PROBABLEMENT CLOS - à confirmer\n"
)


class EvidenceRegistryTest(unittest.TestCase):
    def setUp(self):
        self._tmp = Path(tempfile.mkdtemp())
        self.db = sqlite3.connect(str(self._tmp / "t.db"))
        self.db.execute("CREATE TABLE clauses (referentiel TEXT, numero TEXT, titre TEXT)")
        self.db.executemany(
            "INSERT INTO clauses VALUES (?, ?, ?)",
            [("ISO 22000:2018", "9.3", "Revue de direction"),
             ("ISO 22000:2018", "9.2", "Audit interne")],
        )
        reg.init_schema(self.db)
        self.csv = self._tmp / "car.csv"
        self.csv.write_text(CSV_TEXT, encoding="utf-8-sig")

    def tearDown(self):
        self.db.close()
        shutil.rmtree(self._tmp, ignore_errors=True)

    def test_import_findings_reads_semicolon_csv(self):
        self.assertEqual(reg.import_findings(self.db, self.csv), 2)
        rows = reg.open_findings(self.db)
        self.assertEqual(len(rows), 2)

    def test_reimport_updates_status_without_duplicates(self):
        reg.import_findings(self.db, self.csv)
        reg.import_findings(self.db, self.csv)
        count = self.db.execute("SELECT COUNT(*) FROM findings").fetchone()[0]
        self.assertEqual(count, 2)

    def test_probably_closed_is_still_open(self):
        reg.import_findings(self.db, self.csv)
        statuses = [r["statut"] for r in reg.open_findings(self.db)]
        self.assertIn("PROBABLEMENT CLOS - à confirmer", statuses)

    def test_proposed_link_is_not_evidence(self):
        reg.propose_link(self.db, "ISO 22000:2018", "9.3", "4-management\\revue.pdf", "p.11")
        g = reg.gaps(self.db, today=date(2026, 12, 3))
        self.assertEqual([c["numero"] for c in g["sans_preuve"]], ["9.3", "9.2"])

    def test_confirmed_recent_link_removes_gap(self):
        lid = reg.propose_link(self.db, "ISO 22000:2018", "9.3", "4-management\\revue.pdf", "p.11")
        reg.confirm_link(self.db, lid, "2026-03-01", "document")
        g = reg.gaps(self.db, today=date(2026, 12, 3))
        self.assertEqual([c["numero"] for c in g["sans_preuve"]], ["9.2"])
        self.assertEqual(g["preuve_ancienne"], [])

    def test_old_confirmed_evidence_is_flagged(self):
        lid = reg.propose_link(self.db, "ISO 22000:2018", "9.3", "4-management\\revue.pdf")
        reg.confirm_link(self.db, lid, "2024-01-10", "document")
        g = reg.gaps(self.db, today=date(2026, 12, 3))
        self.assertEqual([c["numero"] for c in g["preuve_ancienne"]], ["9.3"])

    def test_rejected_link_does_not_count(self):
        lid = reg.propose_link(self.db, "ISO 22000:2018", "9.3", "x.pdf")
        reg.reject_link(self.db, lid, "hors sujet")
        g = reg.gaps(self.db, today=date(2026, 12, 3))
        self.assertIn("9.3", [c["numero"] for c in g["sans_preuve"]])

    def test_confirm_rejects_bad_date_and_bad_source(self):
        lid = reg.propose_link(self.db, "ISO 22000:2018", "9.3", "x.pdf")
        with self.assertRaises(ValueError):
            reg.confirm_link(self.db, lid, "03/12/2026", "document")
        with self.assertRaises(ValueError):
            reg.confirm_link(self.db, lid, "2026-12-03", "inconnu")

    def test_confirmed_link_with_only_modification_date_is_flagged_by_source(self):
        lid = reg.propose_link(self.db, "ISO 22000:2018", "9.3", "x.pdf")
        reg.confirm_link(self.db, lid, "2026-06-01", "modification")
        row = self.db.execute("SELECT source_date FROM evidence_links WHERE id=?", (lid,)).fetchone()
        self.assertEqual(row[0], "modification")

    def test_car_closed_only_when_confirmed(self):
        reg.import_findings(self.db, self.csv)
        self.db.execute("UPDATE findings SET statut=? WHERE clause='9.3.2'", (reg.CLOS_CONFIRME,))
        remaining = [r["clause"] for r in reg.open_findings(self.db)]
        self.assertEqual(remaining, ["11.5"])


if __name__ == "__main__":
    unittest.main()
