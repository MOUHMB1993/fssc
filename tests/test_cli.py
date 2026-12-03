import os
import shutil
import tempfile
import unittest
from pathlib import Path

from fssc.inventory.__main__ import main


class CliTest(unittest.TestCase):
    def setUp(self):
        self._tmp = Path(tempfile.mkdtemp())
        self.src = self._tmp / "source"
        self.src.mkdir()
        self.logs = self._tmp / "logs"
        self.out = self._tmp / "out"

    def tearDown(self):
        shutil.rmtree("\\\\?\\" + str(self._tmp), ignore_errors=True)

    def test_refuses_out_inside_source(self):
        code = main(["--source", str(self.src), "--out", str(self.src / "reports"),
                     "--logs", str(self.logs)])
        self.assertEqual(code, 2)
        self.assertEqual(os.listdir(self.src), [])

    def test_refuses_missing_source(self):
        code = main(["--source", str(self._tmp / "nope"), "--out", str(self.out),
                     "--logs", str(self.logs)])
        self.assertEqual(code, 2)

    def test_end_to_end_writes_three_reports(self):
        (self.src / "HACCP").mkdir()
        (self.src / "a.pdf").write_bytes(b"abc")
        (self.src / "HACCP" / "b.docx").write_bytes(b"defgh")
        (self.src / "HACCP" / "c.jfif").write_bytes(b"ij")

        code = main(["--source", str(self.src), "--out", str(self.out),
                     "--logs", str(self.logs)])

        self.assertEqual(code, 0)
        runs = [p for p in self.out.iterdir() if p.is_dir()]
        self.assertEqual(len(runs), 1)
        names = sorted(p.name for p in runs[0].iterdir())
        self.assertEqual(names, ["errors.csv", "inventory.csv", "summary.json"])
        import json
        summary = json.loads((runs[0] / "summary.json").read_text(encoding="utf-8"))
        self.assertEqual(summary["total_files"], 3)
        self.assertEqual(summary["error_count"], 0)


if __name__ == "__main__":
    unittest.main()
