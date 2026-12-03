import shutil
import tempfile
import unittest
from pathlib import Path

import fitz

from fssc.inventory.pdf_probe import probe_pdfs


class PdfProbeTest(unittest.TestCase):
    def setUp(self):
        self._tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self._tmp, ignore_errors=True)

    def test_counts_pages_without_text(self):
        doc = fitz.open()
        page1 = doc.new_page()
        page1.insert_text((72, 72), "Procédure de nettoyage des équipements, " * 3)
        doc.new_page()  # blank page
        doc.save(self._tmp / "rapport.pdf")
        doc.close()

        result = probe_pdfs(self._tmp, ["rapport.pdf"])

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["pages"], 2)
        self.assertEqual(result[0]["pages_without_text"], 1)
        self.assertEqual(result[0]["status"], "ok")

    def test_invalid_pdf_reports_error(self):
        (self._tmp / "faux.pdf").write_bytes(b"ceci n'est pas un pdf")

        result = probe_pdfs(self._tmp, ["faux.pdf"])

        self.assertEqual(result[0]["status"], "error")


if __name__ == "__main__":
    unittest.main()
