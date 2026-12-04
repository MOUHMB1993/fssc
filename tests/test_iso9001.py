"""ISO 9001:2015 dans le référentiel : sommaire, nettoyage du texte, métadonnées."""

import unittest

from fssc.clauses import build


SOMMAIRE = (
    "﻿1\t\nDomaine d’application....................1\n"
    "4\t\nContexte de l’organisme................1\n"
    "4.1\t\nCompréhension de l’organisme et de son contexte..........1\n"
    "7.1.5\t\nRessources pour la surveillance et la mesure.........7\n"
    "10\t\nAmélioration..........20\n"
    "10.3\t\nAmélioration continue..........20\n"
)


class Iso9001ItemsTests(unittest.TestCase):
    def test_clauses_4_to_10_come_from_the_sommaire_without_leaders(self):
        items = build.iso9001_items(SOMMAIRE)
        self.assertEqual(items, [
            ("4", "Contexte de l’organisme"),
            ("4.1", "Compréhension de l’organisme et de son contexte"),
            ("7.1.5", "Ressources pour la surveillance et la mesure"),
            ("10", "Amélioration"),
            ("10.3", "Amélioration continue"),
        ])

    def test_clauses_1_to_3_are_not_requirements(self):
        self.assertEqual(build.iso9001_items(SOMMAIRE)[0][0], "4")


class Iso9001FootersTests(unittest.TestCase):
    def test_header_footer_and_clause_number_lines_are_removed(self):
        text = (
            "﻿ISO 9001:2015(F)\n"
            "L’organisme doit déterminer les enjeux.\n"
            "NORME INTERNATIONALE\n"
            "© ISO 2015 – Tous droits réservés\n"
            "1\n"
            "Date livraison : mardi 6 décembre 2016  13:36:40\n"
            "Client : BATIGEC\n"
            "5.1.1\n"
            "Généralités\n"
        )
        cleaned = build._without_iso9001_footers(text)
        self.assertEqual(cleaned, "L’organisme doit déterminer les enjeux.\nGénéralités")


class Iso9001MetaTests(unittest.TestCase):
    def test_edition_and_language_are_stated_on_the_cover(self):
        edition, langue = build._meta("ISO 9001:2015")
        self.assertIn("2015-09-15", edition)
        self.assertEqual(langue, "fr")


if __name__ == "__main__":
    unittest.main()
