import unittest

from fssc.gap.analysis import classify, keywords


class GapTest(unittest.TestCase):
    def test_keywords_drop_stopwords_and_short_words(self):
        words = keywords("Compréhension de l’organisme et de son contexte")
        self.assertIn("compréhension", words)
        self.assertIn("organisme", words)
        self.assertIn("contexte", words)
        self.assertNotIn("de", words)
        self.assertNotIn("son", words)

    def test_keywords_english_titles(self):
        words = keywords("FOOD DEFENSE (ALL FOOD CHAIN CATEGORIES)")
        self.assertIn("defense", words)
        self.assertNotIn("all", words)

    def test_classify_without_hits_is_gap(self):
        self.assertEqual(classify(0), "Lacune probable")

    def test_classify_with_hits_needs_review(self):
        self.assertEqual(classify(3), "Candidats à examiner")

    def test_reliability_flags_single_generic_word(self):
        from fssc.gap.analysis import reliability
        self.assertTrue(reliability(["sensibilisation"]).startswith("faible"))
        self.assertEqual(reliability(["allergènes", "plan"]), "moyenne")


if __name__ == "__main__":
    unittest.main()
