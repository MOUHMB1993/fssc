import csv
import shutil
import tempfile
import unittest
from pathlib import Path

import fitz

from fssc.index.__main__ import _rows_from_inventory


class IndexCliTest(unittest.TestCase):
    def setUp(self):
        self._tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self._tmp, ignore_errors=True)

    def test_inventory_rows_keep_only_extractable(self):
        inv = self._tmp / "inventory.csv"
        with open(inv, "w", encoding="utf-8-sig", newline="") as fh:
            w = csv.writer(fh, delimiter=";")
            w.writerow(["chemin_relatif", "nom", "extension", "taille_octets", "taille_mo",
                        "date_modification", "dossier_principal", "profondeur",
                        "longueur_chemin", "traitement"])
            w.writerow(["A/plan.pdf", "plan.pdf", ".pdf", 10, "0,00", "2025-01-01T10:00:00",
                        "A", 1, 20, "Extraction directe"])
            w.writerow(["A/vieux.doc", "vieux.doc", ".doc", 10, "0,00", "2025-01-01T10:00:00",
                        "A", 1, 20, "Conversion nécessaire"])

        rows = _rows_from_inventory(inv)

        self.assertEqual(rows, [{"rel_path": "A/plan.pdf", "size_bytes": 10,
                                 "modified": "2025-01-01T10:00:00"}])


if __name__ == "__main__":
    unittest.main()
