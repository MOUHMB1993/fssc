"""Lecture des documents indexés : liste, texte de page, rendu, refus des chemins hors dossier."""

import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path

from fssc.index import store
from fssc.reader import pages as rd


class ReaderTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="reader_test_"))
        self.source = self.tmp / "source"
        self.source.mkdir()
        import fitz
        doc = fitz.open()
        for text in ("Premiere page du test", "Deuxieme page"):
            page = doc.new_page()
            page.insert_text((72, 72), text)
        doc.save(str(self.source / "norme.pdf"))
        doc.close()
        self.conn = sqlite3.connect(self.tmp / "reader.db")
        store.init_db(self.conn)
        self.conn.execute("INSERT INTO documents (rel_path, passages, status, error) VALUES ('norme.pdf', 2, 'ok', '')")
        self.conn.execute("INSERT INTO documents (rel_path, passages, status, error) VALUES ('casse.pdf', 0, 'error', 'bad')")
        self.conn.execute("INSERT INTO documents (rel_path, passages, status, error) VALUES ('note.docx', 1, 'ok', '')")
        self.conn.execute("INSERT INTO passages (text, rel_path, location) VALUES ('texte page un', 'norme.pdf', 'page 1')")
        self.conn.execute("INSERT INTO passages (text, rel_path, location) VALUES ('texte page deux', 'norme.pdf', 'page 2')")
        self.conn.commit()

    def tearDown(self):
        self.conn.close()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_list_keeps_only_readable_pdf(self):
        self.assertEqual(rd.list_documents(self.conn), [("norme.pdf", 2)])

    def test_page_count_and_text(self):
        self.assertEqual(rd.page_count(self.conn, "norme.pdf"), 2)
        self.assertEqual(rd.page_text(self.conn, "norme.pdf", 2), "texte page deux")
        self.assertEqual(rd.page_text(self.conn, "norme.pdf", 9), "")

    def test_render_returns_png(self):
        png = rd.render_page(self.source, "norme.pdf", 1)
        self.assertTrue(png.startswith(b"\x89PNG"))

    def test_render_out_of_range_is_refused(self):
        with self.assertRaises(rd.ReaderError):
            rd.render_page(self.source, "norme.pdf", 5)

    def test_path_outside_source_is_refused(self):
        with self.assertRaises(rd.ReaderError):
            rd.source_file(self.source, "..\\norme.pdf")

    def test_missing_file_is_refused(self):
        with self.assertRaises(rd.ReaderError):
            rd.source_file(self.source, "absent.pdf")


if __name__ == "__main__":
    unittest.main()
