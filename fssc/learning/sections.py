"""Contenu détaillé des leçons, en blocs typés (phase E).

Chaque bloc porte son type, pour que l'apprenant sache ce qui est une exigence officielle et ce
qui est une explication, une recommandation ou un exemple :

- OFFICIEL       : titre ou numéro de clause, avec sa page dans le document indexé. Aucun texte normatif
                   n'est reproduit ici ; le texte officiel se lit dans le document.
- EXPLICATION    : explication pédagogique, écrite pour cet outil. Ce n'est pas le texte de la norme.
- RECOMMANDATION : conseil de mise en œuvre. Ce n'est pas une exigence.
- EXEMPLE        : exemple pédagogique fictif. Ce n'est jamais un enregistrement de SOBCO.
- A_VERIFIER     : point non confirmé par une source. Doit être revu avant toute utilisation.

Le contenu est en attente de revue humaine (statut EN_ATTENTE_REVUE dans learning_lessons).
"""

from typing import Dict, List

BLOCK_TYPES = ("OFFICIEL", "EXPLICATION", "RECOMMANDATION", "EXEMPLE", "A_VERIFIER")

BLOCK_LABELS = {
    "OFFICIEL": "Référence officielle",
    "EXPLICATION": "Explication pédagogique",
    "RECOMMANDATION": "Recommandation de mise en œuvre",
    "EXEMPLE": "Exemple pédagogique (fictif)",
    "A_VERIFIER": "À vérifier",
}

# Clause numbers and pages come from the ISO 22000:2018 reference indexed in the database
# (clauses table, file « ISO 22000 v 2018 Fr.pdf »). Pages are those of the PDF.
ISO22000_CHAPTERS = [
    ("4", "Contexte de l’organisme", 21),
    ("5", "Leadership", 22),
    ("6", "Planification", 24),
    ("7", "Support", 25),
    ("8", "Réalisation des activités opérationnelles", 30),
    ("9", "Évaluation des performances", 43),
    ("10", "Amélioration", 46),
]

SECTIONS: Dict[str, List[dict]] = {
    "s1-structure": [
        {"type": "EXPLICATION", "titre": "Pourquoi une structure commune",
         "texte": ("Une norme de système de management ne décrit pas des machines ni des recettes. Elle "
                   "décrit comment une organisation pense, planifie, fait et vérifie ce qu'elle fait. "
                   "Les chapitres suivent donc une logique : comprendre le contexte, s'engager, planifier, "
                   "disposer des moyens, réaliser, évaluer, améliorer. Connaître cette logique permet de "
                   "retrouver rapidement où se trouve une exigence.")},
        {"type": "OFFICIEL", "titre": "Chapitres de la norme ISO 22000:2018",
         "texte": "\n".join(f"- Chapitre {num} : {titre} (page {page} du document indexé)"
                            for num, titre, page in ISO22000_CHAPTERS),
         "clauses": [num for num, _, _ in ISO22000_CHAPTERS]},
        {"type": "EXPLICATION", "titre": "Le cycle PDCA appliqué au système",
         "texte": ("PDCA signifie Planifier, Faire, Vérifier, Agir. Appliqué à la sécurité des denrées : "
                   "planifier (chapitres 4 à 6), faire (chapitres 7 et 8), vérifier (chapitre 9), agir "
                   "(chapitre 10). Cette correspondance est une aide pédagogique : elle ne remplace pas "
                   "le texte de la norme.")},
        {"type": "EXPLICATION", "titre": "Approche processus",
         "texte": ("Une approche processus consiste à identifier les activités, leurs entrées et sorties, "
                   "leurs responsables, et les liens entre elles. Un système qui ne montre pas ces liens "
                   "est difficile à maîtriser et à auditer.")},
        {"type": "RECOMMANDATION", "titre": "Commencer par une carte des activités",
         "texte": ("Avant de rédiger des procédures, dresser la liste des activités réelles de l'organisation "
                   "(réception, production, stockage, expédition, etc.) et de leurs responsables. Cette "
                   "liste sert ensuite de base aux chapitres 4 à 10.")},
        {"type": "EXEMPLE", "titre": "Exemple pédagogique (fictif)",
         "texte": ("Une entreprise fictive de biscuits identifie quatre processus : réception des matières "
                   "premières, fabrication, conditionnement, expédition. Pour chacun, elle note l'entrée, la "
                   "sortie et le responsable. Ce tableau montre comment relier les chapitres de la norme "
                   "aux activités réelles.")},
        {"type": "EXPLICATION", "titre": "Erreurs fréquentes",
         "texte": ("Confondre le système de management avec un classeur de procédures ; rédiger des "
                   "documents sans savoir qui les applique ; ne pas relier les chapitres entre eux.")},
        {"type": "EXPLICATION", "titre": "Ce que l'auditeur regarde",
         "texte": ("L'auditeur cherche la cohérence : une politique qui correspond aux activités, des "
                   "responsabilités connues du personnel, des processus dont les liens sont démontrés, "
                   "et des enregistrements qui prouvent que le système tourne.")},
        {"type": "A_VERIFIER", "titre": "Lecture à compléter",
         "texte": ("Les références complètes de la norme (numéros de sous-clauses, texte officiel) doivent "
                   "être vérifiées dans le document indexé avant publication de cette leçon.")},
    ],
}


def sections_for(lesson_id: str) -> List[dict]:
    return SECTIONS.get(lesson_id, [])


def referenced_clauses() -> List[str]:
    """All clause numbers cited by an OFFICIEL block, without duplicates."""
    seen: List[str] = []
    for blocks in SECTIONS.values():
        for block in blocks:
            if block["type"] == "OFFICIEL":
                for clause in block.get("clauses", []):
                    if clause not in seen:
                        seen.append(clause)
    return seen
