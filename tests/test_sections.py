"""Phase E : blocs de contenu typés et références vérifiées contre la base."""

import sqlite3
import unittest
from pathlib import Path

from fssc.learning import content, sections

DB = Path(__file__).resolve().parents[1] / "data" / "fssc.db"


class SectionStructureTest(unittest.TestCase):
    def test_every_block_has_a_known_type_and_a_title(self):
        for lesson_id, blocks in sections.SECTIONS.items():
            for block in blocks:
                self.assertIn(block["type"], sections.BLOCK_TYPES, lesson_id)
                self.assertTrue(block["titre"], lesson_id)
                self.assertTrue(block["texte"].strip(), lesson_id)

    def test_sections_belong_to_existing_lessons(self):
        known = {lesson["id"] for lesson in content.LESSONS}
        self.assertTrue(set(sections.SECTIONS) <= known)

    def test_official_blocks_cite_clauses(self):
        for lesson_id, blocks in sections.SECTIONS.items():
            for block in blocks:
                if block["type"] == "OFFICIEL":
                    self.assertTrue(block.get("clauses") or block.get("source_ref"),
                                    f"{lesson_id}: clause or source reference missing")

    def test_chapter_list_covers_clauses_4_to_10(self):
        self.assertEqual([c[0] for c in sections.ISO22000_CHAPTERS], ["4", "5", "6", "7", "8", "9", "10"])

    def test_no_block_pretends_to_be_the_official_text(self):
        # Official blocks only list titles and pages; they must not quote long passages.
        for blocks in sections.SECTIONS.values():
            for block in blocks:
                if block["type"] == "OFFICIEL":
                    self.assertLess(len(block["texte"]), 800)


@unittest.skipUnless(DB.exists(), "base réelle absente")
class SectionReferencesTest(unittest.TestCase):
    """Chapter numbers and pages must match the ISO 22000:2018 entries stored in the database."""

    @classmethod
    def setUpClass(cls):
        conn = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
        try:
            cls.rows = {num: (titre, page) for num, titre, page in conn.execute(
                "SELECT numero, titre, page FROM clauses WHERE referentiel LIKE 'ISO 22000%'")}
        finally:
            conn.close()

    def test_chapter_titles_and_pages_match_the_database(self):
        for num, titre, page in sections.ISO22000_CHAPTERS:
            self.assertIn(num, self.rows, f"clause {num} absente de la base")
            db_titre, db_page = self.rows[num]
            self.assertEqual(db_titre, titre, f"titre différent pour la clause {num}")
            self.assertEqual(db_page, page, f"page différente pour la clause {num}")

    def test_every_referenced_clause_exists(self):
        for num in sections.referenced_clauses():
            self.assertIn(num, self.rows, f"clause {num} absente de la base")


if __name__ == "__main__":
    unittest.main()
