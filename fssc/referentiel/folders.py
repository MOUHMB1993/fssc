"""Dossiers de l'entreprise où chercher la preuve d'une exigence (indication, jamais une preuve).

Les règles associent une exigence (numéro de clause) aux dossiers du répertoire source. C'est un repère de
rangement : seul un lien confirmé par l'utilisateur dans la matrice compte comme preuve.
"""

import re
from typing import Dict, List

M = "4-management\\"
PRP = "7.Programme pré requis\\"
HACCP = "8.Etude HACCP\\"
SUP = "9-exigence supplémentaire\\"

CONTEXTE = M + "1- Contexte"
DOMAINE = M + "2- Domaine"
INFODOC = [M + "3- Informations", M + "6-Informations"]
RISQUES = [M + "4- Risques", M + "8- Mangament"]
PROCESSUS = M + "4-Approche"
COMM = M + "16-Plan de communication"
AUDIT_INT = M + "6- Audit interne"
REVUE = [M + "7- Revue", M + "13-PV revue"]
SWOT = M + "20-SWOT"
POLITIQUE = "3.Politique"
KPI = "11-KPI"
MOC = "13-MOC"
FORMATION = "10-formation"
EQUIP = "15-liste des equipement"
ETALON = "16-etalonnage"
PLAN_ACTION = "15-plan d'action"
RAPPORTS = ["17-Rapport", "18-Rapport de visite", "19.Planing Audit", "25-plan audits"]

PRP_LOCAUX = PRP + "1-2-3-"
PRP_UTILITES = PRP + "4-5-6-"
PRP_NUISIBLES = PRP + "7.PRP"
PRP_DECHETS = PRP + "8.PRP"
PRP_MAINTENANCE = PRP + "9.PRP"
PRP_ACHAT = PRP + "10.PRP"
PRP_STOCKAGE = PRP + "11.PRP"
PRP_CONTAMINATION = PRP + "12-13-14"
PRP_NETTOYAGE = PRP + "15.PRP"
PRP_HYGIENE = PRP + "16.PRP"
PRP_RECYCLAGE = PRP + "17."
PRP_INFO = PRP + "18-"

SUP_TRACA = SUP + "0-"
SUP_RAPPEL = SUP + "1.Retrait"
SUP_CULTURE = SUP + "2-Food culture"
SUP_DEFENSE = SUP + "3-Food defense"
SUP_FRAUDE = SUP + "4-food fraude"
SUP_URGENCE = SUP + "5-situation"
SUP_PNC = SUP + "6-Procedure"
SUP_LIBERATION = SUP + "7-lib"

HACCP_METHODE = HACCP + "0."
HACCP_PLAN = HACCP + "10."
HACCP_VERIF = HACCP + "11."
HACCP_INSPECTION = HACCP + "12-"
HACCP_FT_PF = HACCP + "3.Fiche technique PF"

ISO22000_RULES: Dict[str, List[str]] = {
    "4": [CONTEXTE, DOMAINE, PROCESSUS], "5": [POLITIQUE],
    "4.1": [CONTEXTE, SWOT], "4.2": [CONTEXTE], "4.3": [DOMAINE], "4.4": [PROCESSUS, DOMAINE],
    "5.1": [POLITIQUE] + REVUE[:1], "5.2": [POLITIQUE], "5.3": [PROCESSUS],
    "6.1": RISQUES, "6.2": [KPI], "6.3": [MOC],
    "7.1": [EQUIP, ETALON], "7.2": [FORMATION], "7.3": [FORMATION], "7.4": [COMM], "7.5": INFODOC,
    "8.1": [HACCP_METHODE], "8.2": [PRP], "8.3": [SUP_TRACA], "8.4": [SUP_URGENCE, SUP_RAPPEL],
    "8.5": [HACCP], "8.6": [HACCP_PLAN], "8.7": [ETALON, HACCP_VERIF], "8.8": [HACCP_VERIF, HACCP_INSPECTION],
    "8.9": [SUP_PNC, SUP_LIBERATION],
    "9.1": [KPI, HACCP_INSPECTION], "9.2": [AUDIT_INT], "9.3": REVUE,
    "10.1": [PLAN_ACTION] + RAPPORTS[:1], "10.2": [PLAN_ACTION], "10.3": [PLAN_ACTION],
}

FSSC_RULES: Dict[str, List[str]] = {
    "2.5.1": [PRP_ACHAT], "2.5.2": [PRP_INFO], "2.5.3": [SUP_DEFENSE], "2.5.4": [SUP_FRAUDE],
    "2.5.5": [RAPPORTS[3]], "2.5.6": [PRP_CONTAMINATION], "2.5.7": [PRP_CONTAMINATION, HACCP_INSPECTION],
    "2.5.8": [SUP_CULTURE], "2.5.9": [HACCP_VERIF], "2.5.10": [PRP_STOCKAGE],
    "2.5.11": [PRP_CONTAMINATION], "2.5.12": [HACCP_VERIF], "2.5.13": [HACCP_FT_PF],
    "2.5.14": [SUP_TRACA], "2.5.15": [PRP_MAINTENANCE], "2.5.16": [PRP_DECHETS],
    "2.5.17": [COMM], "2.5.18": [AUDIT_INT],
}

ISO22002_RULES: Dict[str, List[str]] = {
    "4": [PRP_LOCAUX], "5": [PRP_LOCAUX], "6": [PRP_UTILITES], "7": [PRP_NUISIBLES],
    "8": [PRP_DECHETS], "8.2": [PRP_DECHETS, PRP_RECYCLAGE], "9": [PRP_MAINTENANCE],
    "10": [PRP_ACHAT], "11": [PRP_STOCKAGE], "12": [PRP_CONTAMINATION], "13": [PRP_NETTOYAGE],
    "14": [PRP_HYGIENE], "15": [PRP_INFO], "16": [SUP_DEFENSE, SUP_FRAUDE],
    "16.2": [SUP_DEFENSE], "16.3": [SUP_FRAUDE], "17": [PRP_RECYCLAGE],
}

# Titres de regroupement des chapitres ISO 22002 (libellés du projet, pas ceux de la norme).
ISO22002_CHAPTERS = {
    "4": "Site et implantation", "5": "Locaux, structures et stockage", "6": "Utilités",
    "7": "Lutte contre les nuisibles", "8": "Déchets", "9": "Équipements et maintenance", "10": "Achats",
    "11": "Stockage, expédition et transport", "12": "Prévention des contaminations",
    "13": "Nettoyage et désinfection", "14": "Personnel et hygiène", "15": "Information produit et consommateur",
    "16": "Défense alimentaire et fraude", "17": "Reprise (rework)",
}


def _longest(rules: Dict[str, List[str]], numero: str) -> List[str]:
    parts = numero.split(".")
    for end in range(len(parts), 0, -1):
        key = ".".join(parts[:end])
        if key in rules:
            return rules[key]
    return []


def folders_for(referentiel: str, numero: str) -> List[str]:
    """Préfixes de dossiers (chemin relatif) où chercher la preuve de cette exigence."""
    if referentiel.startswith("ISO 22000"):
        return _longest(ISO22000_RULES, numero)
    if referentiel.startswith("FSSC"):
        return _longest(FSSC_RULES, numero)
    if referentiel.startswith("ISO 22002"):
        return _longest(ISO22002_RULES, numero)
    return []


_UPPER_TOKEN = re.compile(r"^[^a-z]+$")
_CLAUSE_NUMBER = re.compile(r"^\d+(\.\d+)+$")


def display_title(referentiel: str, titre: str, extrait: str) -> str:
    """Titre complet pour l'affichage. Les titres FSSC coupés en fin de ligne sont complétés
    avec la suite en majuscules du texte (la base n'est pas modifiée)."""
    titre = (titre or "").strip()
    if not referentiel.startswith("FSSC"):
        return titre
    if titre.endswith(")") and titre.count("(") == titre.count(")"):
        return titre
    words = titre.split()
    for token in (extrait or "").split():
        if _CLAUSE_NUMBER.match(token) or not _UPPER_TOKEN.match(token):
            break
        words.append(token)
        text = " ".join(words)
        if token.endswith(")") and text.count("(") == text.count(")"):
            break
    return " ".join(words)
