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

from fssc.learning.content_fondamentaux import FONDAMENTAUX_LESSONS
from fssc.learning.content_iso22002 import ISO22002_LESSONS
from fssc.learning.content_avance import AVANCE_LESSONS
from fssc.learning.content_audit import AUDIT_LESSONS
from fssc.learning.content_haccp import HACCP_LESSONS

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
    "iso-c4-contexte": [
        {"type": "OFFICIEL", "titre": "Sous-chapitres",
         "texte": ("- 4.1 Compréhension de l'organisme et de son contexte (page 21)\n"
                   "- 4.2 Compréhension des besoins et attentes des parties intéressées (page 21)\n"
                   "- 4.3 Détermination du périmètre d'application du système de management (page 21)\n"
                   "- 4.4 Système de management de la sécurité des denrées alimentaires (page 22)"),
         "clauses": ["4.1", "4.2", "4.3", "4.4"]},
        {"type": "EXPLICATION", "titre": "Pourquoi commencer par le contexte",
         "texte": ("Le système doit correspondre à l'organisme réel : ses produits, ses procédés, ses sites, "
                   "ses clients et ses contraintes. Un système conçu sans cette base traite des dangers qui "
                   "n'existent pas et oublie ceux qui existent.")},
        {"type": "EXPLICATION", "titre": "Contexte, parties intéressées, périmètre",
         "texte": ("Le contexte regroupe les facteurs internes et externes. Les parties intéressées sont les "
                   "personnes ou organismes qui peuvent affecter le système ou être affectés par lui (clients, "
                   "autorités, personnel). Le périmètre précise les produits et les sites couverts.")},
        {"type": "RECOMMANDATION", "titre": "Tenir une liste écrite",
         "texte": ("Lister les facteurs internes et externes, les parties intéressées avec leurs attentes, et "
                   "justifier le périmètre. Réviser cette liste à chaque changement important.")},
        {"type": "EXEMPLE", "titre": "Exemple pédagogique (fictif)",
         "texte": ("Un fabricant fictif de biscuits exporte vers deux pays. Son contexte inclut les exigences "
                   "de ses clients importateurs. Si un site de stockage est exclu du périmètre, cette exclusion "
                   "doit être justifiée par écrit.")},
        {"type": "EXPLICATION", "titre": "Erreurs fréquentes",
         "texte": ("Périmètre trop étroit sans justification ; liste de contexte copiée d'un modèle ; attentes "
                   "des clients oubliées.")},
        {"type": "EXPLICATION", "titre": "Ce que l'auditeur regarde",
         "texte": ("Le périmètre doit correspondre aux produits et sites réellement couverts, et le contexte "
                   "doit avoir été mis à jour.")},
        {"type": "A_VERIFIER", "titre": "À relire avant usage",
         "texte": "Les formulations exactes des sous-chapitres doivent être relues dans le document indexé."},
    ],
    "iso-c5-leadership": [
        {"type": "OFFICIEL", "titre": "Sous-chapitres",
         "texte": ("- 5.1 Leadership et engagement (page 22)\n"
                   "- 5.2 Politique (page 22)\n"
                   "- 5.3 Rôles, responsabilités et autorités au sein de l'organisme (page 23)"),
         "clauses": ["5.1", "5.2", "5.3"]},
        {"type": "EXPLICATION", "titre": "Le rôle de la direction",
         "texte": ("Le système ne fonctionne que si la direction le soutient en actes : ressources, décisions, "
                   "présence aux revues. Le chapitre 5 rend cet engagement explicite.")},
        {"type": "RECOMMANDATION", "titre": "Une politique courte et connue",
         "texte": ("Rédiger une politique brève, signée par la direction, affichée et expliquée au personnel. "
                   "Elle doit correspondre aux activités réelles.")},
        {"type": "RECOMMANDATION", "titre": "Une matrice des responsabilités",
         "texte": ("Associer chaque activité critique à un responsable, avec ce qu'il peut décider. Les "
                   "personnes concernées doivent connaître leur rôle.")},
        {"type": "EXEMPLE", "titre": "Exemple pédagogique (fictif)",
         "texte": ("Dans une entreprise fictive, le directeur signe la politique, et le responsable qualité "
                   "reçoit l'autorité d'arrêter une production en cas de risque. Cette autorité figure dans la "
                   "matrice des rôles.")},
        {"type": "EXPLICATION", "titre": "Erreurs fréquentes",
         "texte": ("Politique qui ne parle que de qualité ; direction absente des revues ; rôles inconnus du "
                   "personnel.")},
        {"type": "EXPLICATION", "titre": "Ce que l'auditeur regarde",
         "texte": ("L'auditeur interroge le personnel sur la politique et sur ses propres responsabilités.")},
        {"type": "A_VERIFIER", "titre": "À relire avant usage",
         "texte": "Les formulations exactes des sous-chapitres doivent être relues dans le document indexé."},
    ],
    "iso-c6-planification": [
        {"type": "OFFICIEL", "titre": "Sous-chapitres",
         "texte": ("- 6.1 Actions à mettre en œuvre face aux risques et opportunités (page 24)\n"
                   "- 6.2 Objectifs du système de management de la sécurité des denrées (page 24)\n"
                   "- 6.3 Planification des modifications (page 25)"),
         "clauses": ["6.1", "6.2", "6.3"]},
        {"type": "EXPLICATION", "titre": "Planifier avant d'agir",
         "texte": ("Le chapitre 6 demande de décider à l'avance quels risques et opportunités traiter, quels "
                   "objectifs suivre et comment gérer les changements.")},
        {"type": "RECOMMANDATION", "titre": "Relier les risques aux analyses",
         "texte": ("Les risques du chapitre 6 doivent être reliés à l'analyse des dangers du chapitre 8. Un "
                   "objectif doit être mesurable, avec un responsable et une échéance.")},
        {"type": "EXEMPLE", "titre": "Exemple pédagogique (fictif)",
         "texte": ("Objectif fictif : réduire de moitié les non-conformités d'hygiène d'ici la fin de l'année, "
                   "mesurées chaque mois par le responsable d'atelier.")},
        {"type": "EXPLICATION", "titre": "Erreurs fréquentes",
         "texte": ("Objectifs non mesurables ; risques sans lien avec les actions ; changements (nouvelle ligne, "
                   "nouveau fournisseur) non évalués.")},
        {"type": "EXPLICATION", "titre": "Ce que l'auditeur regarde",
         "texte": ("L'auditeur vérifie que les objectifs sont suivis et qu'un changement a bien été évalué "
                   "avant sa mise en œuvre.")},
        {"type": "A_VERIFIER", "titre": "À relire avant usage",
         "texte": "Les formulations exactes des sous-chapitres doivent être relues dans le document indexé."},
    ],
    "iso-c7-support": [
        {"type": "OFFICIEL", "titre": "Sous-chapitres",
         "texte": ("- 7.1 Ressources (page 25)\n- 7.2 Compétences (page 27)\n- 7.3 Sensibilisation (page 27)\n"
                   "- 7.4 Communication (page 27)\n- 7.5 Informations documentées (page 29)"),
         "clauses": ["7.1", "7.2", "7.3", "7.4", "7.5"]},
        {"type": "EXPLICATION", "titre": "Les moyens du système",
         "texte": ("Le chapitre 7 couvre ce qui rend le système possible : les ressources, les compétences, "
                   "la sensibilisation, la communication et les documents.")},
        {"type": "RECOMMANDATION", "titre": "Une matrice de compétences",
         "texte": ("Lister les compétences requises par poste, les formations suivies et leur efficacité. Tenir "
                   "un registre des communications importantes.")},
        {"type": "RECOMMANDATION", "titre": "Maîtriser les documents",
         "texte": ("Chaque document porte une version, une date, une approbation. Les versions obsolètes sont "
                   "retirées des postes de travail.")},
        {"type": "EXEMPLE", "titre": "Exemple pédagogique (fictif)",
         "texte": ("Un opérateur fictif suit une formation au nettoyage. Son efficacité est vérifiée par une "
                   "observation sur le terrain, et la date est enregistrée.")},
        {"type": "EXPLICATION", "titre": "Erreurs fréquentes",
         "texte": ("Formations sans vérification d'efficacité ; documents périmés encore utilisés ; "
                   "communication orale seulement.")},
        {"type": "EXPLICATION", "titre": "Ce que l'auditeur regarde",
         "texte": ("L'auditeur contrôle la version des documents utilisés et les preuves de formation.")},
        {"type": "A_VERIFIER", "titre": "À relire avant usage",
         "texte": "Les formulations exactes des sous-chapitres doivent être relues dans le document indexé."},
    ],
    "iso-c8-realisation": [
        {"type": "OFFICIEL", "titre": "Sous-chapitres",
         "texte": ("- 8.1 Planification et maîtrise opérationnelles (page 30)\n"
                   "- 8.2 Programmes prérequis (PRP) (page 30)\n- 8.3 Système de traçabilité (page 31)\n"
                   "- 8.4 Préparation et réponse aux situations d'urgence (page 32)\n"
                   "- 8.5 Maîtrise des dangers (page 32)\n"
                   "- 8.6 Actualisation des informations spécifiant les PRP et le plan de maîtrise (page 39)\n"
                   "- 8.7 Maîtrise des activités de surveillance et de mesure (page 39)\n"
                   "- 8.8 Vérification relative aux PRP et au plan de maîtrise des dangers (page 40)\n"
                   "- 8.9 Maîtrise des non-conformités des produits et des processus (page 40)"),
         "clauses": ["8.1", "8.2", "8.3", "8.4", "8.5", "8.6", "8.7", "8.8", "8.9"]},
        {"type": "EXPLICATION", "titre": "Le cœur opérationnel",
         "texte": ("Le chapitre 8 décrit comment le produit est réellement fabriqué et protégé : PRP, analyse et "
                   "maîtrise des dangers, traçabilité, urgences, surveillance, vérification et non-conformités. "
                   "Les leçons HACCP détaillent la partie dangers.")},
        {"type": "RECOMMANDATION", "titre": "Ordre de travail",
         "texte": ("Mettre en place les PRP d'abord, puis le plan de maîtrise des dangers, puis définir la "
                   "surveillance de chaque mesure de maîtrise.")},
        {"type": "EXEMPLE", "titre": "Exemple pédagogique (fictif)",
         "texte": ("Une ligne fictive de conditionnement dispose d'une mesure de maîtrise (détecteur de métaux). "
                   "Sa surveillance est enregistrée à chaque équipe, et une dérive déclenche une action définie.")},
        {"type": "EXPLICATION", "titre": "Erreurs fréquentes",
         "texte": ("Confondre PRP et CCP ; surveillance sans limite définie ; traçabilité testée une seule fois "
                   "et jamais refaite.")},
        {"type": "EXPLICATION", "titre": "Ce que l'auditeur regarde",
         "texte": ("L'auditeur examine les enregistrements de surveillance et les actions prises après une "
                   "dérive, puis la façon dont la traçabilité a été vérifiée.")},
        {"type": "A_VERIFIER", "titre": "À relire avant usage",
         "texte": "Les formulations exactes des sous-chapitres doivent être relues dans le document indexé."},
    ],
    "iso-c9-evaluation": [
        {"type": "OFFICIEL", "titre": "Sous-chapitres",
         "texte": ("- 9.1 Surveillance, mesure, analyse et évaluation (page 43)\n"
                   "- 9.2 Audit interne (page 44)\n- 9.3 Revue de direction (page 44)"),
         "clauses": ["9.1", "9.2", "9.3"]},
        {"type": "EXPLICATION", "titre": "Mesurer pour décider",
         "texte": ("Le chapitre 9 demande de mesurer, d'analyser et d'évaluer la performance du système, puis "
                   "de vérifier le système par des audits internes et une revue de direction.")},
        {"type": "RECOMMANDATION", "titre": "Un tableau de bord simple",
         "texte": ("Choisir peu d'indicateurs, les relier aux objectifs du chapitre 6, et présenter les "
                   "résultats à la revue de direction.")},
        {"type": "EXEMPLE", "titre": "Exemple pédagogique (fictif)",
         "texte": ("Un audit interne fictif révèle que les nettoyages ne sont pas enregistrés. Le constat est "
                   "traité en 10.1 et la revue de direction en reçoit le bilan.")},
        {"type": "EXPLICATION", "titre": "Erreurs fréquentes",
         "texte": ("Indicateurs sans objectif ; audit interne confié à la personne auditée ; revue de direction "
                   "sans décision.")},
        {"type": "EXPLICATION", "titre": "Ce que l'auditeur regarde",
         "texte": ("L'auditeur vérifie que les audits internes couvrent tout le périmètre et que la revue de "
                   "direction aboutit à des décisions suivies.")},
        {"type": "A_VERIFIER", "titre": "À relire avant usage",
         "texte": ("Les sous-chapitres 9.1.1, 9.1.2, 9.3.1, 9.3.2 et 9.3.3 doivent être relus dans le "
                   "document indexé ; leurs titres sont dans la base.")},
    ],
    "iso-c10-amelioration": [
        {"type": "OFFICIEL", "titre": "Sous-chapitres",
         "texte": ("- 10.1 Non-conformité et actions correctives (page 46)\n"
                   "- 10.2 Amélioration continue (page 46)\n- 10.3 Actualisation du système de management de la "
                   "sécurité des denrées (page 46)"),
         "clauses": ["10.1", "10.2", "10.3"]},
        {"type": "EXPLICATION", "titre": "Corriger puis améliorer",
         "texte": ("Une non-conformité est d'abord traitée (correction), puis sa cause est éliminée pour qu'elle "
                   "ne revienne pas. L'amélioration continue fait progresser le système dans son ensemble.")},
        {"type": "RECOMMANDATION", "titre": "Traiter la cause",
         "texte": ("Pour chaque non-conformité : corriger, rechercher la cause, décider d'une action corrective, "
                   "vérifier son efficacité.")},
        {"type": "EXEMPLE", "titre": "Exemple pédagogique (fictif)",
         "texte": ("Une étiquette fictive est mal imprimée. La correction remplace les étiquettes, la cause "
                   "(modèle non vérifié) conduit à ajouter une vérification au démarrage de chaque lot.")},
        {"type": "EXPLICATION", "titre": "Erreurs fréquentes",
         "texte": ("Corriger sans chercher la cause ; fermer une action sans vérifier son efficacité ; "
                   "amélioration sans indicateur.")},
        {"type": "EXPLICATION", "titre": "Ce que l'auditeur regarde",
         "texte": ("L'auditeur suit une non-conformité de bout en bout : constat, correction, cause, action, "
                   "vérification d'efficacité.")},
        {"type": "A_VERIFIER", "titre": "À relire avant usage",
         "texte": "Les formulations exactes des sous-chapitres doivent être relues dans le document indexé."},
    ],
}


# Phase E, lot P2 : blocs de la leçon portés par content_haccp.py (sources : CXC 1-1969).
SECTIONS.update({lesson["id"]: lesson["sections"] for lesson in HACCP_LESSONS})
# Phase E, lot P1 : fondamentaux (CXC 1-1969 et guide FSSC v6).
SECTIONS.update({lesson["id"]: lesson["sections"] for lesson in FONDAMENTAUX_LESSONS})
SECTIONS.update({lesson["id"]: lesson["sections"] for lesson in ISO22002_LESSONS})
SECTIONS.update({lesson["id"]: lesson["sections"] for lesson in AVANCE_LESSONS})
SECTIONS.update({lesson["id"]: lesson["sections"] for lesson in AUDIT_LESSONS})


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
