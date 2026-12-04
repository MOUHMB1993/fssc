"""Phase 1 : métadonnées des exigences (requirement_meta) et exigences ISO 22002 vérifiables."""

import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path

from fssc.clauses.build import iso22002_rows, iso22002_items
from fssc.core import migrations as mg


class RequirementMetaMigrationTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="std_test_"))
        self.path = self.tmp / "test.db"
        conn = sqlite3.connect(self.path)
        conn.execute(
            "CREATE TABLE clauses (referentiel TEXT, numero TEXT, titre TEXT, extrait TEXT, "
            "source TEXT, page INTEGER, statut TEXT DEFAULT 'à valider', PRIMARY KEY (referentiel, numero))"
        )
        conn.execute("INSERT INTO clauses VALUES ('ISO 22000:2018','4.1','Contexte','x','ISO 22000 v 2018 Fr.pdf',14,'à valider')")
        conn.execute("INSERT INTO clauses VALUES ('FSSC 22000 v7 — 2.5','2.5.1','Titre','y','FSSC-22000-Scheme-Version-7.pdf',18,'à valider')")
        conn.commit()
        conn.close()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_migration_adds_meta_for_existing_clauses(self):
        conn = sqlite3.connect(self.path)
        mg.migrate(conn)
        rows = {
            (r[0], r[1]): r[2:]
            for r in conn.execute(
                "SELECT referentiel, numero, edition, langue, categorie, applicabilite, verification "
                "FROM requirement_meta"
            )
        }
        conn.close()
        self.assertEqual(len(rows), 2)
        iso = rows[("ISO 22000:2018", "4.1")]
        self.assertEqual(iso[0], "ISO 22000:2018, deuxième édition 2018-06")
        self.assertEqual(iso[1], "fr")
        self.assertEqual(iso[2], "exigence officielle")
        self.assertEqual(iso[3], "à vérifier")
        fssc = rows[("FSSC 22000 v7 — 2.5", "2.5.1")]
        self.assertEqual(fssc[0], "FSSC 22000 Version 7.0, mai 2026")
        self.assertEqual(fssc[1], "en")

    def test_migration_is_idempotent(self):
        conn = sqlite3.connect(self.path)
        mg.migrate(conn)
        self.assertEqual(mg.migrate(conn), [])
        count = conn.execute("SELECT COUNT(*) FROM requirement_meta").fetchone()[0]
        conn.close()
        self.assertEqual(count, 2)


class GapSeparationTest(unittest.TestCase):
    """ISO 9001 is a reference only (kept out of the gaps); ISO 22002 requirements are in the gaps (decision 2026-12-04)."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="gap_test_"))
        self.conn = sqlite3.connect(self.tmp / "gap.db")
        self.conn.execute(
            "CREATE TABLE clauses (referentiel TEXT, numero TEXT, titre TEXT, extrait TEXT, "
            "source TEXT, page INTEGER, statut TEXT DEFAULT 'à valider', PRIMARY KEY (referentiel, numero))"
        )
        self.conn.execute("INSERT INTO clauses (referentiel, numero, titre) VALUES ('ISO 22000:2018','4.1','Contexte')")
        self.conn.execute("INSERT INTO clauses (referentiel, numero, titre) VALUES ('ISO 22002-1:2025','4.1','Boundaries')")
        self.conn.execute("INSERT INTO clauses (referentiel, numero, titre) VALUES ('ISO 22002-100:2025','7.2.1','Pest')")
        self.conn.execute("INSERT INTO clauses (referentiel, numero, titre) VALUES ('ISO 9001:2015','4.1','Contexte')")
        self.conn.commit()
        from fssc.evidence import registry
        registry.init_schema(self.conn)
        self.registry = registry

    def tearDown(self):
        self.conn.close()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_iso9001_not_in_gaps_but_iso22002_is(self):
        result = self.registry.gaps(self.conn)
        refs = {row["referentiel"] for row in result["sans_preuve"]}
        self.assertEqual(refs, {"ISO 22000:2018", "ISO 22002-1:2025", "ISO 22002-100:2025"})

    def test_iso22002_1_pointer_clauses_are_not_gaps(self):
        self.conn.execute("INSERT INTO clauses (referentiel, numero, titre, extrait) VALUES "
                          "('ISO 22002-1:2025','5.1','General','The requirements in ISO 22002-100 shall apply.')")
        self.conn.execute("INSERT INTO clauses (referentiel, numero, titre, extrait) VALUES "
                          "('ISO 22002-1:2025','6.2','Water','The requirements in ISO 22002-100 and the following shall apply. Water')")
        self.conn.commit()
        nums = {n for r, n, _ in self.registry.gap_clauses(self.conn) if r == "ISO 22002-1:2025"}
        self.assertNotIn("5.1", nums)
        self.assertIn("6.2", nums)

    def test_gap_clause_list_excludes_iso9001(self):
        refs = {r for r, _, _ in self.registry.gap_clauses(self.conn)}
        self.assertEqual(refs, {"ISO 22000:2018", "ISO 22002-1:2025", "ISO 22002-100:2025"})


class Iso22002ExtractionTest(unittest.TestCase):
    # Layout of the official English text: contents first, then the body with the same numbers.
    SAMPLE = [
        (3, "Foreword\n4.1 Boundaries of the site/facility.......... 5\n4.2 Environment.......... 5\n"),
        (5, "4 Construction and layout of buildings\n"
            "4.1 Boundaries of the site/facility\n"
            "The site and facilities shall be defined and the boundaries documented and controlled for the food operation.\n"
            "© ISO 2025 – All rights reserved\n"
            "4.2 Environment\n"
            "The organization shall assess the environment around the facility for sources of contamination and shall document the result.\n"
            "7 Pest control\n"
            "7.1 General\n"
            "© ISO 2025 – All rights reserved\n"),
    ]

    def test_body_entries_are_kept_and_contents_are_ignored(self):
        text = "\n".join(t for _, t in self.SAMPLE)
        items = dict(iso22002_items(text))
        self.assertIn("4.1", items)
        self.assertEqual(items["4.1"], "Boundaries of the site/facility")
        self.assertIn("4.2", items)
        self.assertNotIn("7.1", items, "chapter-level 'General' without requirement text is not an entry")

    def test_cross_reference_clauses_are_kept_and_categorised(self):
        # ISO 22002-1 often says only that the Part 100 requirements apply: the clause exists, and is a reference.
        text = (
            "4.2 Environment\n"
            "The requirements in ISO 22002-100 shall apply.\n"
            "© ISO 2025 – All rights reserved\n"
            "4.3 Construction and layout\n"
            "The requirements in ISO 22002-100 shall apply. Drains shall not pass over product areas.\n"
        )
        numbers = [number for number, _ in iso22002_items(text)]
        self.assertEqual(numbers, ["4.2", "4.3"])
        rows = iso22002_rows([(9, text)], "ISO 22002-1:2025", "1-iso_22002-1_2025en.pdf")
        by_number = {r["numero"]: r for r in rows}
        self.assertEqual(by_number["4.2"]["categorie"], "renvoi vers ISO 22002-100")
        self.assertEqual(by_number["4.3"]["categorie"], "exigence officielle")

    def test_contents_lines_scope_and_terms_are_not_entries(self):
        text = (
            "5.4 Storage of food, packaging materials, ingredients and non-food chemicals.........2\n"
            "The storage area shall be separated from the production area and kept clean and dry at all times.\n"
            "1 Scope\n"
            "This document specifies the prerequisite programmes for the food manufacturing sector and more.\n"
            "3.1 cleaning in place\n"
            "The removal of soil from equipment surfaces by circulating solutions without disassembly.\n"
        )
        numbers = [number for number, _ in iso22002_items(text)]
        self.assertEqual(numbers, [])

    def test_rows_carry_official_reference_and_page(self):
        rows = iso22002_rows(self.SAMPLE, "ISO 22002-1:2025", "1-iso_22002-1_2025en.pdf")
        by_number = {r["numero"]: r for r in rows}
        self.assertEqual(by_number["4.1"]["page"], 5)
        self.assertEqual(by_number["4.1"]["source"], "1-iso_22002-1_2025en.pdf")
        self.assertEqual(by_number["4.1"]["referentiel"], "ISO 22002-1:2025")
        self.assertNotIn("©", by_number["4.1"]["extrait"], "copyright footer removed from excerpt")
        self.assertTrue(by_number["4.1"]["extrait"].startswith("The site and facilities shall be defined"))


if __name__ == "__main__":
    unittest.main()
