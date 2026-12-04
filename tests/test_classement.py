"""Classement des documents selon la structure FSSC 22000 : règles et export."""

import csv
import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path

from fssc.classement import export as ex
from fssc.classement.rules import CATEGORIES, classify


class RulesTest(unittest.TestCase):
    def test_veille_is_legal(self):
        self.assertEqual(classify("1- veille reglementaire\\1-Juridique\\0-j officiel\\loi.pdf")[0], "LEG")

    def test_supplementary_requirements(self):
        self.assertEqual(classify("9-exigence supplémentaire\\3-Food defense\\plan.docx")[0], "SUP")

    def test_haccp_and_acrylamide(self):
        self.assertEqual(classify("8.Etude HACCP\\10.Plan maitrise HACCP\\plan.pdf")[0], "HACCP")
        self.assertEqual(classify("10-acrylamide\\note.pdf")[0], "HACCP")

    def test_prp_folder(self):
        self.assertEqual(classify("7.Programme pré requis\\15.PRP Nettoyage\\fiche.docx")[0], "PRP")

    def test_audit_internal_beats_management_rule(self):
        self.assertEqual(classify("4-management\\6- Audit interne\\rapport.pdf")[0], "AUD")
        self.assertEqual(classify("4-management\\4-Approche processus\\p.docx")[0], "SMQ")

    def test_reference_documents(self):
        self.assertEqual(classify("FSSC-22000-Scheme-Version-7.pdf")[0], "REF")
        self.assertEqual(classify("iso_22002-1_2025en.pdf")[0], "REF")

    def test_unknown_folder_is_not_forced(self):
        self.assertEqual(classify("dossier inconnu\\a.pdf"), ("NC", ""))

    def test_every_code_is_defined(self):
        for _fragment, code in __import__("fssc.classement.rules", fromlist=["RULES"]).RULES:
            self.assertIn(code, CATEGORIES)


class ExportTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="classement_test_"))
        self.db = self.tmp / "t.db"
        conn = sqlite3.connect(self.db)
        conn.execute("CREATE TABLE documents (rel_path TEXT, status TEXT, passages INTEGER)")
        conn.executemany("INSERT INTO documents VALUES (?, ?, ?)", [
            ("1- veille reglementaire\\a.pdf", "ok", 4),
            ("inconnu\\b.docx", "no_text", 0),
        ])
        conn.commit()
        conn.close()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_export_writes_semicolon_csv_and_counts(self):
        target = self.tmp / "out.csv"
        counts = ex.export(target, self.db)
        self.assertEqual(counts["LEG"], 1)
        self.assertEqual(counts["NC"], 1)
        with open(target, encoding="utf-8-sig", newline="") as fh:
            reader = list(csv.DictReader(fh, delimiter=";"))
        self.assertEqual(len(reader), 2)
        self.assertEqual(reader[0]["Catégorie"], "LEG")
        self.assertEqual(reader[1]["Règle appliquée"], "(aucune)")


if __name__ == "__main__":
    unittest.main()
