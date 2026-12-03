"""Search hints for the gap analysis.

These are SEARCH AIDS written by the developer (French and English terms that appear in
factory records). They are not requirement texts. The user must review them.
Clauses without a hint list fall back to the keywords of their title.
"""

import re
from typing import List

# Folders and file names that hold references, not factory records.
_REFERENCE_MARKERS = (
    "veille reglementaire", "veille réglementaire", "docuemnt audite", "document audite",
    "reference", "référence", "guidance", "scheme", "iso", "ts 22002", "isots",
    "norme", "codex", "cxc", "cxg", "loi ", "decret", "décret", "arrêté", "arrete",
    "sqf", "tiefenbacher", "techtime",
)

HINTS = {
    "4": ["contexte de l'organisme", "enjeux", "parties intéressées"],
    "4.1": ["enjeux externes", "enjeux internes", "analyse swot", "contexte de l'organisme"],
    "4.2": ["parties intéressées", "attentes"],
    "4.3": ["périmètre", "domaine d'application"],
    "4.4": ["smsda", "système de management"],
    "5": ["leadership", "engagement de la direction"],
    "5.1": ["engagement de la direction", "leadership et engagement"],
    "5.2": ["politique qualité", "politique de sécurité", "politique sécurité"],
    "5.3": ["organigramme", "responsabilités", "rôles et responsabilités"],
    "6": ["planification"],
    "6.1": ["analyse des risques", "risques et opportunités"],
    "6.2": ["objectifs", "indicateurs"],
    "6.3": ["modification", "moc"],
    "7.1": ["ressources", "infrastructure", "maintenance préventive"],
    "7.2": ["compétences", "formation", "habilitation"],
    "7.3": ["sensibilisation"],
    "7.4": ["communication"],
    "7.5": ["informations documentées", "enregistrement", "liste des documents"],
    "8.1": ["plan de maîtrise", "maîtrise opérationnelle"],
    "8.2": ["prp", "programme prérequis", "programmes prérequis"],
    "8.3": ["traçabilité", "rappel"],
    "8.4": ["situation d'urgence", "plan d'urgence", "préparation et réponse"],
    "8.5": ["analyse des dangers", "haccp", "ccp", "point critique"],
    "8.6": ["mise à jour", "actualisation"],
    "8.7": ["surveillance", "étalonnage", "mesure"],
    "8.8": ["vérification", "validation"],
    "8.9": ["non-conformité", "produit non conforme", "retrait", "rappel"],
    "9": ["évaluation des performances", "indicateurs", "kpi"],
    "9.1": ["indicateurs", "kpi", "analyse et évaluation", "surveillance"],
    "9.2": ["audit interne", "audit interne"],
    "9.3": ["revue de direction", "management review"],
    "10": ["amélioration"],
    "10.1": ["non-conformité", "actions correctives", "car"],
    "10.2": ["amélioration continue"],
    "10.3": ["mise à jour", "actualisation"],
    "2.5.1": ["fournisseur", "achats", "services"],
    "2.5.2": ["étiquetage", "étiquette", "labeling"],
    "2.5.3": ["food defense", "défense", "malveillance", "plan de défense"],
    "2.5.4": ["food fraud", "fraude alimentaire", "fraude"],
    "2.5.5": ["logo"],
    "2.5.6": ["allergène", "allergènes", "allergen"],
    "2.5.7": ["surveillance environnementale", "environmental monitoring", "écouvillon"],
    "2.5.8": ["culture", "sensibilisation"],
    "2.5.9": ["contrôle qualité", "quality control"],
    "2.5.10": ["transport", "stockage", "entrepôt"],
    "2.5.11": ["contamination croisée", "cross-contamination"],
    "2.5.12": ["vérification des prp", "verification des prp"],
    "2.5.13": ["produit fini", "libération"],
    "2.5.14": ["traçabilité"],
    "2.5.15": ["équipement", "étalonnage", "maintenance"],
    "2.5.16": ["gaspillage", "pertes", "déchets"],
    "2.5.17": ["communication", "autorité", "client"],
    "2.5.18": ["fonction centrale", "audit interne", "multi-site"],
}

# English equivalents, used by the search as extra phrases.
ENGLISH = {
    "9.3": ["management review"],
    "9.2": ["internal audit"],
    "2.5.3": ["food defense"],
    "2.5.6": ["allergen"],
    "7.2": ["competence", "training"],
    "2.5.9": ["quality control"],
}


def is_internal(rel_path: str) -> bool:
    """True for factory records; False for standards, guidance and legal texts."""
    lowered = rel_path.lower()
    return not any(marker in lowered for marker in _REFERENCE_MARKERS)


def hints_for(number: str, title: str) -> List[str]:
    """Search phrases for a requirement: curated hints, English terms, then title keywords."""
    terms = list(HINTS.get(number, []))
    terms += ENGLISH.get(number, [])
    if not terms:
        words = re.findall(r"[A-Za-zÀ-ÿ]{5,}", title.lower().replace("’", "'"))
        terms = [w for w in words if w not in {"generalites", "généralités"}][:3]
    seen, unique = set(), []
    for t in terms:
        if t not in seen:
            seen.add(t)
            unique.append(t)
    return unique


def match_expression(terms: List[str]) -> str:
    """FTS5 expression: each term is a quoted phrase, joined with OR."""
    return " OR ".join('"' + t.replace('"', '""') + '"' for t in terms)
