"""Vue unique chapitres → exigences → documents du dossier."""

import csv
import io
import sqlite3
import unittest

from fssc.evidence import registry
from fssc.referentiel import folders as fd
from fssc.referentiel import tree

ISO = "ISO 22000:2018"
FSSC = "FSSC 22000 v7 — 2.5"
P1 = "ISO 22002-1:2025"
P100 = "ISO 22002-100:2025"


class FoldersTest(unittest.TestCase):
    def test_longest_prefix_wins(self):
        self.assertEqual(fd.folders_for(ISO, "9.3.2"), fd.REVUE)
        self.assertEqual(fd.folders_for(P1, "16.2"), [fd.SUP_DEFENSE])
        self.assertEqual(fd.folders_for(P100, "7.2.1"), [fd.PRP_NUISIBLES])

    def test_unknown_referentiel_has_no_folder(self):
        self.assertEqual(fd.folders_for("ISO 9001:2015", "4.1"), [])

    def test_truncated_fssc_title_is_completed(self):
        self.assertEqual(
            fd.display_title(FSSC, "PRODUCT",
                             "DESIGN AND DEVELOPMENT (FOOD CHAIN (SUB)CATEGORIES BIII, C & K) A product design"),
            "PRODUCT DESIGN AND DEVELOPMENT (FOOD CHAIN (SUB)CATEGORIES BIII, C & K)")
        self.assertEqual(fd.display_title(FSSC, "FOOD DEFENSE (ALL FOOD CHAIN CATEGORIES)", "The organization"),
                         "FOOD DEFENSE (ALL FOOD CHAIN CATEGORIES)")
        self.assertEqual(fd.display_title(ISO, "Politique", "L'organisme"), "Politique")


class TreeTest(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.db.execute("CREATE TABLE documents (rel_path TEXT)")
        self.db.execute("CREATE TABLE clauses (referentiel TEXT, numero TEXT, titre TEXT, extrait TEXT, "
                        "source TEXT, page INTEGER, statut TEXT)")
        registry.init_schema(self.db)
        self.db.executemany("INSERT INTO documents VALUES (?)", [
            ("3.Politique qualité\\politique.pdf",), ("4-management\\7- Revue\\pv1.pdf",),
            ("9-exigence supplémentaire\\3-Food defense\\proc.pdf",)])
        self.db.executemany("INSERT INTO clauses VALUES (?, ?, ?, ?, ?, ?, 'à valider')", [
            (ISO, "5", "Leadership", "", "iso.pdf", 22),
            (ISO, "5.1", "Leadership et engagement", "La direction doit", "iso.pdf", 22),
            (ISO, "5.2", "Politique", "La direction doit établir", "iso.pdf", 23),
            (FSSC, "2.5", "FSSC 22000 ADDITIONAL REQUIREMENTS", "2.5.1", "v7.pdf", 19),
            (FSSC, "2.5.3", "FOOD DEFENSE (ALL FOOD CHAIN CATEGORIES)", "The organization shall", "v7.pdf", 20),
            (P1, "4.1", "Boundaries", "The requirements in ISO 22002-100 shall apply.", "p1.pdf", 6),
            (P1, "12.3", "Allergen control", "The requirements in ISO 22002-100 shall apply. and the following", "p1.pdf", 9),
        ])
        self.db.execute("INSERT INTO evidence_links (referentiel, numero, rel_path, location, statut, date_preuve) "
                        "VALUES (?, '5.2', '3.Politique qualité\\politique.pdf', 'page 1', 'confirme', '2026-01-10')",
                        (ISO,))
        self.db.execute("INSERT INTO evidence_links (referentiel, numero, rel_path, location, statut) "
                        "VALUES (?, '5.1', '4-management\\7- Revue\\pv1.pdf', 'page 2', 'propose')", (ISO,))
        self.db.commit()
        self.chapters = tree.build(self.db)

    def _find(self, ref, numero):
        for ch in self.chapters:
            for ex in ch["exigences"]:
                if ch["referentiel"] == ref and ex["numero"] == numero:
                    return ch, ex
        self.fail(f"{ref} {numero} absent")

    def test_chapter_title_and_states(self):
        ch, ex = self._find(ISO, "5.2")
        self.assertEqual(ch["chapitre"], "5")
        self.assertEqual(ch["titre"], "Leadership")
        self.assertEqual(ex["etat"], tree.ETAT_CONFIRME)
        self.assertEqual(ex["confirmes"][0]["location"], "page 1")
        self.assertEqual(self._find(ISO, "5.1")[1]["etat"], tree.ETAT_PROPOSE)

    def test_probable_folder_counts_documents(self):
        ex = self._find(ISO, "5.2")[1]
        self.assertEqual(ex["dossiers"], [{"dossier": fd.POLITIQUE, "documents": 1}])
        self.assertEqual(self._find(FSSC, "2.5.3")[1]["dossiers"][0]["documents"], 1)

    def test_fssc_chapter_is_the_clause_itself(self):
        ch, ex = self._find(FSSC, "2.5.3")
        self.assertEqual(ch["chapitre"], "2.5.3")
        self.assertEqual(ex["etat"], tree.ETAT_AUCUNE)

    def test_pointer_is_not_a_requirement(self):
        self.assertEqual(self._find(P1, "4.1")[1]["etat"], tree.ETAT_RENVOI)
        self.assertEqual(self._find(P1, "12.3")[1]["etat"], tree.ETAT_AUCUNE)

    def test_iso9001_is_not_listed(self):
        self.assertNotIn("ISO 9001:2015", {c["referentiel"] for c in self.chapters})

    def test_csv_has_one_row_per_requirement_with_evidence(self):
        text = tree.csv_bytes(self.chapters).decode("utf-8-sig")
        rows = list(csv.DictReader(io.StringIO(text), delimiter=";"))
        row = next(r for r in rows if r["Clause"] == "5.2")
        self.assertIn("politique.pdf — page 1", row["Preuves confirmées (fichier — lieu)"])
        self.assertIn("(1)", row["Dossier(s) probable(s) (documents indexés)"])


if __name__ == "__main__":
    unittest.main()
