import csv
import shutil
import sqlite3
import tempfile
import unittest
from datetime import date
from pathlib import Path

from fssc.evidence import registry as reg
from fssc.readiness import build


class ReadinessTest(unittest.TestCase):
    def setUp(self):
        self._tmp = Path(tempfile.mkdtemp())
        self.db = sqlite3.connect(str(self._tmp / "t.db"))
        self.db.execute("CREATE TABLE clauses (referentiel TEXT, numero TEXT, titre TEXT)")
        self.db.executemany("INSERT INTO clauses VALUES (?, ?, ?)", [
            ("ISO 22000:2018", "9.2", "Audit interne"),
            ("ISO 22000:2018", "8.3", "Traçabilité"),
            ("ISO 22000:2018", "5.1", "Politique"),
        ])
        reg.init_schema(self.db)
        self.today = date(2026, 12, 3)
        # 9.2: recent, confirmed once -> needs second confirmation
        link = reg.propose_link(self.db, "ISO 22000:2018", "9.2", "audit.pdf", "page 1")
        reg.confirm_link(self.db, link, "2025-12-26", "document", "")
        # 8.3: recent and second-confirmed
        link = reg.propose_link(self.db, "ISO 22000:2018", "8.3", "retrait.pdf", "page 6")
        reg.confirm_link(self.db, link, "2026-01-19", "document", "")
        reg.second_confirm(self.db, link)
        # 5.1: only a proposed link
        reg.propose_link(self.db, "ISO 22000:2018", "5.1", "politique.docx", "")

    def tearDown(self):
        self.db.close()
        shutil.rmtree(self._tmp, ignore_errors=True)

    def test_checklist_states_and_actions(self):
        rows = {r["numero"]: r for r in build.checklist_rows(self.db, self.today)}
        self.assertEqual(rows["9.2"]["etat"], "Preuve confirmée, seconde confirmation à faire")
        self.assertEqual(rows["8.3"]["etat"], "Preuve confirmée (deux confirmations)")
        self.assertEqual(rows["5.1"]["etat"], "Lien proposé à confirmer")
        self.assertEqual(rows["5.1"]["liens_proposes"], 1)

    def test_proposed_link_is_not_counted_as_evidence(self):
        rows = {r["numero"]: r for r in build.checklist_rows(self.db, self.today)}
        self.assertEqual(rows["5.1"]["preuve_confirmee"], "")

    def test_old_evidence_is_flagged(self):
        link = reg.propose_link(self.db, "ISO 22000:2018", "5.1", "ancien.pdf", "p. 2")
        reg.confirm_link(self.db, link, "2021-01-01", "document", "")
        rows = {r["numero"]: r for r in build.checklist_rows(self.db, self.today)}
        self.assertEqual(rows["5.1"]["etat"], "Preuve ancienne")

    def test_report_contains_disclaimer_and_counts(self):
        text = build.render_report(self.db, self.today)
        self.assertIn(build.DISCLAIMER, text)
        self.assertIn("Exigences listées : **3**", text)
        self.assertIn("Exigences avec preuve confirmée : **2**", text)
        self.assertIn("en attente de seconde confirmation : **1**", text)

    def test_chapter_heading_is_not_listed_as_gap(self):
        self.db.execute("INSERT INTO clauses VALUES (?, ?, ?)", ("ISO 22000:2018", "8", "Réalisation"))
        self.db.execute("INSERT INTO clauses VALUES (?, ?, ?)", ("ISO 22000:2018", "8.1", "Généralités"))
        self.db.commit()
        rows = {r["numero"]: r for r in build.checklist_rows(self.db, self.today)}
        self.assertEqual(rows["8"]["type"], "chapitre")
        self.assertEqual(rows["8.1"]["type"], "exigence")
        text = build.render_report(self.db, self.today)
        self.assertNotIn("— Réalisation", text)
        gaps = reg.gaps(self.db, today=self.today)
        self.assertNotIn("8", [g["numero"] for g in gaps["sans_preuve"]])
        self.assertIn("8.1", [g["numero"] for g in gaps["sans_preuve"]])
        self.assertIn("Exigences listées : **4**", text)

    def test_generate_writes_csv_and_report(self):
        out = build.generate(self.db, self.today, self._tmp / "reports")
        with open(out["checklist"], encoding="utf-8-sig", newline="") as fh:
            rows = list(csv.DictReader(fh, delimiter=";"))
        self.assertEqual(len(rows), 3)
        self.assertTrue(out["report"].read_text(encoding="utf-8").startswith("# Rapport de préparation"))


if __name__ == "__main__":
    unittest.main()
