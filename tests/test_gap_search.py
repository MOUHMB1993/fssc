import unittest

from fssc.gap.hints import hints_for, is_internal, match_expression


class GapSearchTest(unittest.TestCase):
    def test_reference_documents_are_excluded(self):
        self.assertFalse(is_internal("1- veille reglementaire\\1-Juridique\\ISO 22000 v 2018 Fr.pdf"))
        self.assertFalse(is_internal("2 docuemnt audite et reference FSSC22000\\x.pdf"))
        self.assertFalse(is_internal("9-exigence supplémentaire\\3-Food defense\\0-reference\\guide.pdf"))
        self.assertFalse(is_internal("FSSC-22000-Scheme-Version-7.pdf"))

    def test_internal_documents_are_kept(self):
        self.assertTrue(is_internal("4-management\\13-PV revue de direction\\Revue de Direction SMSDA SOBCO.pdf"))
        self.assertTrue(is_internal("17-Rapport et plan daction\\MPP Food defense SOBCO 2025.xlsx"))

    def test_hints_for_known_clause(self):
        terms = hints_for("9.3", "Revue de direction")
        self.assertIn("revue de direction", terms)
        self.assertIn("management review", terms)

    def test_hints_fall_back_to_title_keywords(self):
        terms = hints_for("99.9", "Compréhension de l’organisme et de son contexte")
        self.assertTrue(any("compr" in t for t in terms))

    def test_match_expression_quotes_phrases_and_escapes(self):
        expr = match_expression(["revue de direction", 'mot "piégé"'])
        self.assertEqual(expr, '"revue de direction" OR "mot ""piégé"""')


if __name__ == "__main__":
    unittest.main()
