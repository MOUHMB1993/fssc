import unittest

from fssc.inventory.handling import HANDLING_LABELS_FR, classify_handling


class HandlingTest(unittest.TestCase):
    def test_known_types(self):
        self.assertEqual(classify_handling("Plan HACCP.PDF"), "extractable")
        self.assertEqual(classify_handling("Procédure audit interne V2.doc"), "needs_conversion")
        self.assertEqual(classify_handling("photo.jfif"), "image")
        self.assertEqual(classify_handling("SGS 2025.rar"), "unsupported")

    def test_temp_and_system(self):
        self.assertEqual(classify_handling("~$Plan daction.xlsx"), "temp_or_system")
        self.assertEqual(classify_handling("Thumbs.db"), "temp_or_system")
        self.assertEqual(classify_handling("desktop.ini"), "temp_or_system")

    def test_unknown(self):
        self.assertEqual(classify_handling("LISEZMOI"), "unknown")
        self.assertEqual(classify_handling("fichier.xyz"), "unknown")

    def test_every_category_has_french_label(self):
        for key in [
            "extractable",
            "needs_conversion",
            "image",
            "unsupported",
            "temp_or_system",
            "unknown",
        ]:
            self.assertIn(key, HANDLING_LABELS_FR)


if __name__ == "__main__":
    unittest.main()
