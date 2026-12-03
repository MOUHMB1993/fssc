import shutil
import tempfile
import unittest
from pathlib import Path

import fitz
import openpyxl
import docx
from pptx import Presentation

from fssc.extract.extractors import extract


class ExtractorsTest(unittest.TestCase):
    def setUp(self):
        self._tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self._tmp, ignore_errors=True)

    def test_pdf_returns_one_passage_per_page(self):
        doc = fitz.open()
        p1 = doc.new_page()
        p1.insert_text((72, 72), "Exigence 8.5.1 : plan de maîtrise des allergènes")
        p2 = doc.new_page()
        p2.insert_text((72, 72), "Gestion des clés et accès")
        doc.save(self._tmp / "plan.pdf")
        doc.close()

        passages = list(extract(self._tmp / "plan.pdf"))

        self.assertEqual([p.location for p in passages], ["page 1", "page 2"])
        self.assertIn("allergènes", passages[0].text)
        self.assertIn("clés", passages[1].text)

    def test_docx_paragraphs_and_tables(self):
        d = docx.Document()
        d.add_paragraph("Procédure de nettoyage")
        table = d.add_table(rows=1, cols=2)
        table.rows[0].cells[0].text = "Zone"
        table.rows[0].cells[1].text = "Fréquence"
        d.save(self._tmp / "proc.docx")

        passages = list(extract(self._tmp / "proc.docx"))
        joined = " ".join(p.text for p in passages)

        self.assertIn("Procédure de nettoyage", joined)
        self.assertIn("Fréquence", joined)
        self.assertTrue(all(p.location for p in passages))

    def test_xlsx_one_passage_per_sheet(self):
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Contrôles"
        ws["A1"] = "Température four"
        ws["B1"] = "chaque 2 h"
        ws2 = wb.create_sheet("Étalonnage")
        ws2["A1"] = "Balance 5 kg"
        wb.save(self._tmp / "suivi.xlsx")

        passages = list(extract(self._tmp / "suivi.xlsx"))

        self.assertEqual({p.location for p in passages}, {"feuille Contrôles", "feuille Étalonnage"})
        self.assertIn("Température four", " ".join(p.text for p in passages))

    def test_pptx_one_passage_per_slide(self):
        prs = Presentation()
        slide = prs.slides.add_slide(prs.slide_layouts[5])
        slide.shapes.title.text = "Formation HACCP"
        prs.save(self._tmp / "formation.pptx")

        passages = list(extract(self._tmp / "formation.pptx"))

        self.assertEqual(passages[0].location, "diapositive 1")
        self.assertIn("Formation HACCP", passages[0].text)

    def test_vsdx_text_per_page(self):
        import zipfile
        ns = "http://schemas.microsoft.com/office/visio/2012/main"
        xml = (
            f'<?xml version="1.0" encoding="utf-8"?>'
            f'<PageContents xmlns="{ns}"><Shapes><Shape>'
            f'<Text>Réception des <cp>matières</cp> premières</Text>'
            f'</Shape></Shapes></PageContents>'
        )
        path = self._tmp / "schema.vsdx"
        with zipfile.ZipFile(path, "w") as z:
            z.writestr("visio/pages/page1.xml", xml)

        passages = list(extract(path))

        self.assertEqual(passages[0].location, "page 1")
        self.assertIn("Réception des matières premières", passages[0].text)

    def test_unsupported_extension_raises(self):
        (self._tmp / "film.mp4").write_bytes(b"0")
        with self.assertRaises(ValueError):
            list(extract(self._tmp / "film.mp4"))


if __name__ == "__main__":
    unittest.main()
