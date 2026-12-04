"""Classement des documents selon la structure FSSC 22000 (lecture du chemin, sans IA).

Le classement se fait sur le dossier d'origine : c'est une règle de rangement, pas une lecture du contenu.
Un document placé dans un dossier mal nommé peut donc être mal classé ; la colonne « regle » permet de le voir.
Chaque document reçoit aussi une nature : norme officielle, légal/réglementaire, document interne,
enregistrement/preuve, ou à vérifier (les quatre types distingués dans le cahier des charges).
"""

from typing import Dict, List, NamedTuple, Tuple


class Category(NamedTuple):
    code: str
    libelle: str
    clauses: str
    nature: str


CATEGORIES: Dict[str, Category] = {
    "REF": Category("REF", "Référentiel FSSC 22000 et normes", "Schéma FSSC v7 ; ISO 22000:2018 ; ISO/TS 22002-1",
                    "Norme officielle"),
    "LEG": Category("LEG", "Exigences légales et réglementaires", "Veille réglementaire (Algérie)",
                    "Légal / réglementaire"),
    "SMQ": Category("SMQ", "Système de management", "ISO 22000 cl. 4 à 6, 9.3, 10 ; processus, politique, revue",
                    "Document interne"),
    "PRP": Category("PRP", "Programmes prérequis (PRP)", "ISO/TS 22002-1 ; FSSC v7 cl. 2.5",
                    "Document interne"),
    "HACCP": Category("HACCP", "Analyse des dangers et plan HACCP / PRPo", "ISO 22000 cl. 8.5",
                      "Document interne"),
    "SUP": Category("SUP", "Exigences supplémentaires FSSC (défense, fraude, traçabilité, rappel)",
                    "FSSC v7 cl. 2.5 (exigences additionnelles)", "Document interne"),
    "RES": Category("RES", "Ressources : formation, équipements, étalonnage", "ISO 22000 cl. 7.1 à 7.2",
                    "Document interne"),
    "AUD": Category("AUD", "Audits, plans d'action et CAR", "ISO 22000 cl. 9.2, 10.2 ; FSSC v7 cl. 2.5",
                    "Enregistrement / preuve"),
    "PERF": Category("PERF", "Indicateurs et performance", "ISO 22000 cl. 9.1", "Enregistrement / preuve"),
    "PIL": Category("PIL", "Pilotage du projet de certification (interne)", "Hors référentiel",
                    "Document interne"),
    "NC": Category("NC", "Non classé", "À vérifier", "À vérifier"),
}

# (fragment du chemin normalisé en minuscules, code catégorie). Le premier fragment trouvé l'emporte :
# les règles les plus précises sont placées avant les règles générales.
RULES: List[Tuple[str, str]] = [
    ("2 docuemnt audite et reference", "REF"),
    ("fssc-22000-scheme", "REF"),
    ("iso_22002", "REF"),
    ("iso_ts_22002", "REF"),
    ("les exigence  prp iso ts", "PRP"),
    ("les controle et les frequence", "PRP"),
    ("1- veille reglementaire", "LEG"),
    ("9-exigence supplémentaire", "SUP"),
    ("8.etude haccp", "HACCP"),
    ("10-acrylamide", "HACCP"),
    ("7.programme pré requis", "PRP"),
    ("4-management\\6- audit interne", "AUD"),
    ("4-management", "SMQ"),
    ("13-moc", "SMQ"),
    ("3.politique qualité", "SMQ"),
    ("5-fiche identite", "SMQ"),
    ("10-formation", "RES"),
    ("15-liste des equipement", "RES"),
    ("16-etalonnage", "RES"),
    ("11-kpi", "PERF"),
    ("15-plan d'action", "AUD"),
    ("17-rapport", "AUD"),
    ("18-rapport de visite", "AUD"),
    ("19.planing audit", "AUD"),
    ("25-plan audits", "AUD"),
    ("0-etat d'avancement", "PIL"),
]


def _normalise(rel_path: str) -> str:
    return rel_path.replace("/", "\\").casefold()


def classify(rel_path: str) -> Tuple[str, str]:
    """(code catégorie, fragment de règle appliqué). « NC » si aucune règle ne correspond."""
    path = _normalise(rel_path)
    for fragment, code in RULES:
        if fragment.casefold() in path:
            return code, fragment
    return "NC", ""
