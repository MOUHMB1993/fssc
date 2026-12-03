import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import docx
import fitz

from fssc.index import store


def _row(rel, size, modified="2025-01-01T10:00:00"):
    return {"rel_path": rel, "size_bytes": size, "modified": modified}


class StoreTest(unittest.TestCase):
    def setUp(self):
        self._tmp = Path(tempfile.mkdtemp())
        self.src = self._tmp / "src"
        self.src.mkdir()
        self.db = sqlite3.connect(str(self._tmp / "fssc.db"))
        store.init_db(self.db)

    def tearDown(self):
        self.db.close()
        shutil.rmtree(self._tmp, ignore_errors=True)

    def _pdf(self, rel, text):
        doc = fitz.open()
        doc.new_page().insert_text((72, 72), text)
        doc.save(self.src / rel)
        doc.close()

    def _docx(self, rel, text):
        d = docx.Document()
        d.add_paragraph(text)
        d.save(self.src / rel)

    def test_search_returns_source_and_location(self):
        self._pdf("audit.pdf", "Plan de maîtrise des allergènes validé")
        self._docx("proc.docx", "Nettoyage des équipements de ligne")
        rows = [_row("audit.pdf", 1), _row("proc.docx", 1)]
        store.index_batch(self.db, self.src, rows)

        hits = store.search(self.db, "allergènes")

        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0]["rel_path"], "audit.pdf")
        self.assertEqual(hits[0]["location"], "page 1")
        self.assertIn("allergènes", hits[0]["snippet"])

    def test_unchanged_files_are_not_reprocessed(self):
        self._pdf("a.pdf", "Texte de test numéro un")
        rows = [_row("a.pdf", 1)]
        store.index_batch(self.db, self.src, rows)
        with mock.patch.object(store, "extract") as spy:
            store.index_batch(self.db, self.src, rows)
        spy.assert_not_called()

    def test_changed_file_is_reprocessed(self):
        self._pdf("a.pdf", "Ancien contenu de la procédure")
        store.index_batch(self.db, self.src, [_row("a.pdf", 1)])
        self._pdf("a.pdf", "Nouveau contenu de la procédure")
        store.index_batch(self.db, self.src, [_row("a.pdf", 2)])
        self.assertEqual(store.search(self.db, "Nouveau")[0]["rel_path"], "a.pdf")
        self.assertEqual(store.search(self.db, "Ancien"), [])

    def test_error_is_recorded_and_batch_continues(self):
        (self.src / "casse.pdf").write_bytes(b"pas un pdf")
        self._pdf("bon.pdf", "Contenu lisible du document")
        report = store.index_batch(self.db, self.src,
                                   [_row("casse.pdf", 1), _row("bon.pdf", 1)])
        self.assertEqual(report["error"], 1)
        self.assertEqual(report["ok"], 1)
        status = dict(self.db.execute("SELECT rel_path, status FROM documents").fetchall())
        self.assertEqual(status["casse.pdf"], "error")
        self.assertEqual(status["bon.pdf"], "ok")

    def test_search_accepts_quotes_and_apostrophes(self):
        self._pdf("x.pdf", "Procédure d’hygiène et \"contrôle\"")
        store.index_batch(self.db, self.src, [_row("x.pdf", 1)])
        self.assertEqual(len(store.search(self.db, 'd’hygiène "contrôle"')), 1)


if __name__ == "__main__":
    unittest.main()
