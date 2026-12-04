"""Phase F : validation de la formation (références, hors ligne, rendu de toutes les pages)."""

import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest

from fssc.core import migrations as mg
from fssc.learning import content

ROOT = Path(__file__).resolve().parents[1]
REAL_DB = ROOT / "data" / "fssc.db"


class LessonReferenceTest(unittest.TestCase):
    @unittest.skipUnless(REAL_DB.exists(), "base réelle absente")
    def test_every_lesson_clause_exists_in_the_reference_database(self):
        conn = sqlite3.connect(f"file:{REAL_DB}?mode=ro", uri=True)
        try:
            known = {r[0] for r in conn.execute("SELECT DISTINCT numero FROM clauses")}
        finally:
            conn.close()
        missing = {(lesson["id"], c) for lesson in content.LESSONS for c in lesson["clauses"]
                   if c not in known}
        self.assertEqual(missing, set())

    def test_academy_table_matches_the_lesson_content(self):
        tmp = Path(tempfile.mkdtemp(prefix="phase_f_"))
        try:
            conn = sqlite3.connect(tmp / "f.db")
            mg.migrate(conn)
            rows = dict(conn.execute("SELECT id, clauses FROM learning_lessons"))
            conn.close()
            for lesson in content.LESSONS:
                self.assertEqual(rows[lesson["id"]], ";".join(lesson["clauses"]), lesson["id"])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class OfflineGuardTest(unittest.TestCase):
    def test_only_the_ai_client_opens_network_connections(self):
        allowed = {ROOT / "fssc" / "ai" / "client.py"}
        offenders = []
        for folder in ("fssc", "app"):
            for path in (ROOT / folder).rglob("*.py"):
                text = path.read_text(encoding="utf-8")
                if "urllib.request" in text or "import socket" in text or "import requests" in text:
                    if path not in allowed:
                        offenders.append(str(path.relative_to(ROOT)))
        self.assertEqual(offenders, [], "network access outside the AI client")


PAGES = ["dashboard", "search", "matrix", "documents", "car", "gaps", "learning", "assistant", "settings"]


@unittest.skipUnless(REAL_DB.exists(), "base réelle absente")
class PageRenderTest(unittest.TestCase):
    """Every page renders without exception on a copy of the real database (the real file is untouched)."""

    def test_all_pages_render(self):
        tmp = Path(tempfile.mkdtemp(prefix="pages_"))
        try:
            db_copy = tmp / "fssc.db"
            shutil.copy(REAL_DB, db_copy)
            for name in PAGES:
                script = tmp / f"page_{name}.py"
                script.write_text(
                    "import sys\n"
                    f"sys.path.insert(0, r'{ROOT}')\n"
                    "from pathlib import Path\n"
                    "from app import views\n"
                    f"views.DB_PATH = Path(r'{db_copy}')\n"
                    f"views.{'learning' if name == 'learning' else name}()\n",
                    encoding="utf-8")
                at = AppTest.from_file(str(script), default_timeout=180)
                at.run()
                self.assertEqual([e.value for e in at.exception], [], f"page {name}")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
