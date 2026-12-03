import unittest

from fssc.clauses.parser import Clause, find_clauses


class ClauseParserTest(unittest.TestCase):
    def test_finds_numbered_headings_with_body(self):
        text = (
            "4.1 Compréhension de l’organisme et de son contexte\n"
            "L’organisme doit déterminer les enjeux externes et internes.\n"
            "4.2 Compréhension des besoins et attentes des parties intéressées\n"
            "L’organisme doit déterminer les parties intéressées.\n"
        )

        clauses = find_clauses(text)

        self.assertEqual([c.number for c in clauses], ["4.1", "4.2"])
        self.assertEqual(clauses[0].title, "Compréhension de l’organisme et de son contexte")
        self.assertIn("enjeux externes", clauses[0].body)
        self.assertNotIn("parties intéressées", clauses[0].body)

    def test_ignores_table_of_contents_dots_and_page_numbers(self):
        text = (
            "4.1 Compréhension de l’organisme ........................ 7\n"
            "42\n"
            "5.1 Leadership et engagement\n"
            "La direction doit démontrer son engagement.\n"
        )

        clauses = find_clauses(text)

        self.assertEqual([c.number for c in clauses], ["5.1"])

    def test_uppercase_titles_for_fssc_requirements(self):
        text = (
            "2.5.10 TRANSPORT, STORAGE AND WAREHOUSING\n"
            "The organization shall control transport conditions.\n"
        )

        clauses = find_clauses(text)

        self.assertEqual(clauses[0].number, "2.5.10")
        self.assertEqual(clauses[0].title, "TRANSPORT, STORAGE AND WAREHOUSING")

    def test_number_on_its_own_line_with_title_below(self):
        text = (
            "2.5.1\n"
            "MANAGEMENT OF SERVICES AND PURCHASED MATERIALS (ALL\n"
            "FOOD CHAIN CATEGORIES)\n"
            "a) In addition to clause 7.1.6 of ISO 22000:2018, the organization shall ensure.\n"
            "2.5.3\n"
            "FOOD DEFENSE (ALL FOOD CHAIN CATEGORIES)\n"
            "The organization shall assess threats.\n"
        )

        clauses = find_clauses(text)

        self.assertEqual([c.number for c in clauses], ["2.5.1", "2.5.3"])
        self.assertEqual(clauses[0].title,
                         "MANAGEMENT OF SERVICES AND PURCHASED MATERIALS (ALL FOOD CHAIN CATEGORIES)")
        self.assertIn("clause 7.1.6", clauses[0].body)

    def test_page_footer_is_not_a_heading(self):
        text = "18 of 80\n2.5.10 TRANSPORT, STORAGE AND WAREHOUSING\nThe organization shall control.\n"
        clauses = find_clauses(text)
        self.assertEqual([c.number for c in clauses], ["2.5.10"])

    def test_locate_bodies_for_known_titles(self):
        from fssc.clauses.parser import locate_bodies
        lines = [
            (12, "Domaine d’application"),
            (12, "Le présent document spécifie des exigences."),
            (21, "Contexte de l’organisme"),
            (21, "Compréhension de l’organisme et de son contexte"),
            (21, "L’organisme doit déterminer les enjeux."),
            (22, "Compréhension des besoins et attentes des parties intéressées"),
            (22, "L’organisme doit déterminer les parties intéressées."),
        ]
        items = [("4.1", "Compréhension de l’organisme et de son contexte"),
                 ("4.2", "Compréhension des besoins et attentes des parties intéressées")]

        found = locate_bodies(lines, items)

        self.assertEqual(found["4.1"][0], 21)
        self.assertIn("enjeux", found["4.1"][1])
        self.assertNotIn("parties", found["4.1"][1])
        self.assertIn("parties intéressées", found["4.2"][1])

    def test_clause_is_dataclass_with_fields(self):
        clauses = find_clauses("8.3 Système de traçabilité\nLe système doit permettre le rappel.\n")
        self.assertIsInstance(clauses[0], Clause)
        self.assertEqual(clauses[0].number, "8.3")


if __name__ == "__main__":
    unittest.main()
