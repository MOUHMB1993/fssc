import csv
import json
import tempfile
import unittest
from pathlib import Path

from fssc.inventory.reports import (
    build_summary,
    write_errors_csv,
    write_inventory_csv,
    write_summary_json,
)
from fssc.inventory.scanner import FileRecord, ScanError


def _rec(i, rel="A/f.pdf", name="f.pdf", ext=".pdf", size=10, folder="A",
         handling="extractable", path_length=50):
    return FileRecord(
        rel_path=rel, name=name, extension=ext, size_bytes=size,
        modified="2025-06-01T10:00:00", top_folder=folder, depth=1,
        path_length=path_length, handling=handling,
    )


class ReportsTest(unittest.TestCase):
    def setUp(self):
        self._tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        import shutil
        shutil.rmtree(self._tmp, ignore_errors=True)

    def test_inventory_csv_roundtrip_accents(self):
        records = [
            _rec(1, rel="Procédure d’hygiène.docx", name="Procédure d’hygiène.docx",
                 ext=".docx", folder="(racine)"),
            _rec(2),
        ]
        out = self._tmp / "inventory.csv"

        count = write_inventory_csv(records, out)

        self.assertEqual(count, 2)
        raw = out.read_bytes()
        self.assertTrue(raw.startswith(b"\xef\xbb\xbf"))
        with open(out, encoding="utf-8-sig", newline="") as fh:
            rows = list(csv.reader(fh, delimiter=";"))
        self.assertEqual(rows[0], [
            "chemin_relatif", "nom", "extension", "taille_octets", "taille_mo",
            "date_modification", "dossier_principal", "profondeur",
            "longueur_chemin", "traitement",
        ])
        self.assertEqual(rows[1][1], "Procédure d’hygiène.docx")

    def test_errors_csv_writes_rows(self):
        out = self._tmp / "errors.csv"
        count = write_errors_csv([ScanError("X/y", "PermissionError", "denied")], out)
        self.assertEqual(count, 1)
        with open(out, encoding="utf-8-sig", newline="") as fh:
            rows = list(csv.reader(fh, delimiter=";"))
        self.assertEqual(rows[0], ["chemin_relatif", "type_erreur", "message"])
        self.assertEqual(rows[1], ["X/y", "PermissionError", "denied"])

    def test_summary_counts(self):
        records = [
            _rec(1, rel="A/rapport.pdf", name="rapport.pdf", folder="A", size=10),
            _rec(2, rel="B/rapport.pdf", name="rapport.pdf", folder="B", size=10),
            _rec(3, rel="B/vide.docx", name="vide.docx", ext=".docx", size=0,
                 folder="B", handling="extractable"),
            _rec(4, rel="B/~$x.docx", name="~$x.docx", ext=".docx", size=5,
                 folder="B", handling="temp_or_system"),
            _rec(5, rel="C/film.mp4", name="film.mp4", ext=".mp4", size=100,
                 folder="C", handling="unsupported"),
        ]

        summary = build_summary(records, [], "S:\\src", "t0", "t1")

        self.assertEqual(summary["total_files"], 5)
        self.assertEqual(summary["by_extension"][".pdf"]["count"], 2)
        self.assertEqual(summary["likely_duplicates"], {"groups": 1, "files": 2})
        self.assertEqual(summary["empty_files_count"], 1)
        self.assertEqual(summary["by_handling"]["unsupported"]["count"], 1)
        self.assertEqual(summary["by_handling"]["unsupported"]["label_fr"], "Non traité")
        self.assertEqual(summary["error_count"], 0)

    def test_largest_files_sorted_and_capped(self):
        records = [_rec(i, rel=f"A/f{i}.pdf", name=f"f{i}.pdf", size=i) for i in range(25)]
        summary = build_summary(records, [], "S:\\src", "t0", "t1")
        sizes = [f["size_bytes"] for f in summary["largest_files"]]
        self.assertEqual(len(sizes), 20)
        self.assertEqual(sizes, sorted(sizes, reverse=True))

    def test_summary_json_roundtrip(self):
        summary = build_summary([_rec(1)], [], "S:\\src", "t0", "t1")
        out = self._tmp / "summary.json"
        write_summary_json(summary, out)
        loaded = json.loads(out.read_text(encoding="utf-8"))
        self.assertEqual(loaded["total_files"], 1)


if __name__ == "__main__":
    unittest.main()
