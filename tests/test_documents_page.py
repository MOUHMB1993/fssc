"""Page « Gestion documentaire » : chargement sans erreur et présence dans la navigation."""

import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
PAGE_SCRIPT = Path(__file__).resolve().parent / "page_documents.py"


class DocumentsPageTest(unittest.TestCase):
    def test_page_renders_without_exception(self):
        at = AppTest.from_file(str(PAGE_SCRIPT), default_timeout=60).run()
        self.assertEqual(len(at.exception), 0, [e.value for e in at.exception])
        titles = [t.value for t in at.title]
        self.assertIn("Gestion documentaire", titles)

    def test_page_is_in_navigation(self):
        main = (ROOT / "app" / "main.py").read_text(encoding="utf-8")
        self.assertIn('st.Page(views.documents, title="Gestion documentaire")', main)


if __name__ == "__main__":
    unittest.main()
