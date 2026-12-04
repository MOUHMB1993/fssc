"""Leçons P7 « Compétences professionnelles en audit ». Phase E, lot P7.

Sources :
- FSSC 22000 version 7.0 (mai 2026), partie 3 « Requirements for the Certification Process » : §5.4.2 (p. 39),
  §5.9 (p. 41), §6.1 (p. 42), §6.2 à 6.2.3 (p. 43 à 44). Pages = numéros de page du PDF.
- ISO 22000:2018, version française du projet : 9.2 (audit interne), 10.1 (non-conformité et actions
  correctives), pages de la table « clauses ».
- ISO 19011 (lignes directrices pour l'audit) n'est pas dans le dossier du projet : la planification ne s'appuie
  que sur la partie 3 de FSSC 22000 v7. À confirmer avant publication.

La leçon s12-fonction-centrale-audit est dans content.py et n'est pas modifiée ici. Depuis la migration 15, elle
est rattachée au parcours P4 (module M4-8), et non plus à P7.
Le module M7-6 contient des scénarios SIMULÉS et fictifs : ils ne décrivent pas un audit réel.
Toutes les leçons restent en attente de revue humaine (EN_ATTENTE_REVUE).
"""

AUDIT_NORME = "FSSC 22000 v7 (partie 3) ; ISO 22000:2018"
AUDIT_EDITION = "Version 7.0, mai 2026 (EN) ; 2018-06 (FR)"
AUDIT_DOCUMENT = "FSSC 22000 v7 (EN), partie 3 ; ISO 22000 v 2018 Fr.pdf"

AUDIT_MODULES = [
    ("M7-2", "Planification d'un audit"),
    ("M7-3", "Preuves objectives et entretiens"),
    ("M7-4", "Rédaction des constats et des non-conformités"),
    ("M7-5", "Actions correctives et suivi"),
    ("M7-6", "Scénarios pratiques simulés"),
]

_RELIRE = {
    "type": "A_VERIFIER", "titre": "À relire avant usage",
    "texte": ("Les paraphrases de cette leçon doivent être relues par un auditeur. Les délais et règles cités "
              "proviennent de la partie 3 de FSSC 22000 v7 : à vérifier dans le texte officiel avant usage."),
}

AUDIT_LESSONS = [
    {
        "id": "audit-planification",
        "module": "M7-2",
        "semaine": 29,
        "titre": "Planification d'un audit",
        "source_page": "FSSC 22000 v7, partie 3, 5.4.2 (p. 39), 5.9 (p. 41), 6.1 g) (p. 42)",
        "objectifs": [
            "Connaître les exigences de compétence de l'équipe d'audit (5.9).",
            "Comprendre les règles du plan d'audit, notamment pour un audit inopiné (5.4.2).",
        ],
        "questions": [
            {"q": "Selon FSSC 22000 v7, partie 3, 5.9 1), les membres d'une équipe d'audit doivent :",
             "options": ["Respecter les exigences de compétence fixées par la Fondation (partie 4)",
                         "Être choisis par le client",
                         "Ne pas avoir de formation spécifique",
                         "Être remplacés chaque jour"],
             "bonne": 0,
             "explication": "5.9 1) : tous les membres de l'équipe respectent les exigences de compétence de la partie 4 du référentiel (p. 41).",
             "reference": "FSSC 22000 v7, partie 3, 5.9 1), p. 41"},
            {"q": "Pour un audit inopiné, le plan d'audit :",
             "options": ["N'est pas communiqué avant la réunion d'ouverture",
                         "Est envoyé une semaine avant au site",
                         "Est affiché sur le site",
                         "Est établi par le client"],
             "bonne": 0,
             "explication": "5.4.2 2) : l'entreprise n'est pas prévenue de la date, et le plan d'audit n'est pas partagé avant la réunion d'ouverture (p. 39).",
             "reference": "FSSC 22000 v7, partie 3, 5.4.2 2), p. 39"},
            {"q": "Tout écart par rapport au plan d'audit doit :",
             "options": ["Être justifié et documenté dans le rapport d'audit",
                         "Être ignoré s'il est mineur",
                         "Être décidé par l'auditeur sans trace",
                         "Être effacé après l'audit"],
             "bonne": 0,
             "explication": "6.1 g) : les écarts par rapport au plan d'audit sont justifiés et documentés dans le rapport (p. 42).",
             "reference": "FSSC 22000 v7, partie 3, 6.1 g), p. 42"},
        ],
        "sections": [
            {"type": "OFFICIEL", "titre": "Référence de la source",
             "texte": "FSSC 22000 v7, partie 3 : 5.4.2 (p. 39), 5.9 (p. 41), 6.1 g) et h) (p. 42).",
             "source_ref": "FSSC 22000 v7 partie 3 : 5.4.2 ; 5.9 ; 6.1"},
            {"type": "EXPLICATION", "titre": "Préparer sans prévenir",
             "texte": ("Un audit inopiné se prépare sans date connue du site. Le plan est établi, les écarts sont "
                       "justifiés et la durée de l'audit est calculée et déclarée.")},
            {"type": "A_VERIFIER", "titre": "Référence de planification à confirmer",
             "texte": ("ISO 19011 n'est pas dans le dossier du projet. Cette leçon ne cite donc que la partie 3 de FSSC 22000 v7 : "
                       "la méthode de planification de l'audit reste à confirmer avant publication.")},
        ],
    },
    {
        "id": "audit-preuves",
        "module": "M7-3",
        "semaine": 30,
        "titre": "Preuves objectives et entretiens",
        "source_page": "FSSC 22000 v7, partie 3, 6.1 d), e), i) (p. 42) ; ISO 22000:2018, 9.2 (p. 44)",
        "objectifs": [
            "Savoir ce qu'un constat doit contenir, et en particulier la preuve objective (6.1 i).",
            "Comprendre la différence entre vérifier les conditions procédurales et opérationnelles (6.1 d).",
        ],
        "questions": [
            {"q": "Selon FSSC 22000 v7, partie 3, 6.1 i), chaque non-conformité enregistrée dans le rapport doit comporter :",
             "options": ["L'exigence, l'énoncé de l'écart, son niveau de gravité et la preuve objective",
                         "Uniquement le nom de l'opérateur concerné",
                         "Uniquement la date de l'audit",
                         "Une appréciation sur la personne"],
             "bonne": 0,
             "explication": "6.1 i) : pour chaque non-conformité, l'exigence, l'énoncé de l'écart, sa gravité et la preuve objective sont consignés (p. 42).",
             "reference": "FSSC 22000 v7, partie 3, 6.1 i), p. 42"},
            {"q": "Selon 6.1 d), l'audit doit vérifier :",
             "options": ["Les conditions procédurales et opérationnelles du système, pour en évaluer l'efficacité",
                         "Uniquement les documents archivés",
                         "Uniquement le site internet de l'entreprise",
                         "Uniquement les coûts de production"],
             "bonne": 0,
             "explication": "6.1 d) : les conditions procédurales et opérationnelles sont vérifiées pour évaluer l'efficacité du système (p. 42).",
             "reference": "FSSC 22000 v7, partie 3, 6.1 d), p. 42"},
            {"q": "Une exigence déclarée non applicable (N/A) doit :",
             "options": ["Être justifiée dans la partie concernée du rapport, quand l'option N/A existe",
                         "Être supprimée du rapport sans trace",
                         "Être considérée comme conforme sans justification",
                         "Être décidée par le client"],
             "bonne": 0,
             "explication": "6.1 e) : l'option N/A n'existe que pour certaines clauses, et la justification est enregistrée (p. 42).",
             "reference": "FSSC 22000 v7, partie 3, 6.1 e), p. 42"},
        ],
        "sections": [
            {"type": "OFFICIEL", "titre": "Référence de la source",
             "texte": "FSSC 22000 v7, partie 3, 6.1 d), e), i) (p. 42) ; ISO 22000:2018, 9.2 (p. 44).",
             "source_ref": "FSSC 22000 v7 partie 3 : 6.1 ; ISO 22000:2018 9.2"},
            {"type": "EXPLICATION", "titre": "Un constat, une preuve",
             "texte": ("Un constat repose sur une preuve objective : document, enregistrement, observation consignée. "
                       "Un entretien complète la preuve, il ne la remplace pas.")},
            _RELIRE,
        ],
    },
    {
        "id": "audit-constats",
        "module": "M7-4",
        "semaine": 31,
        "titre": "Rédaction des constats et des non-conformités",
        "source_page": "FSSC 22000 v7, partie 3, 6.1 i) (p. 42), 6.2 (p. 43)",
        "objectifs": [
            "Connaître les trois niveaux de gravité des non-conformités (6.2).",
            "Rédiger un constat rattaché à la bonne exigence, sans jugement de personne.",
        ],
        "questions": [
            {"q": "Selon FSSC 22000 v7, partie 3, 6.2, combien de niveaux de gravité des non-conformités existent ?",
             "options": ["Trois : mineure, majeure, critique",
                         "Deux : mineure et majeure",
                         "Quatre",
                         "Un seul"],
             "bonne": 0,
             "explication": "6.2 : trois niveaux de gravité, mineure, majeure et critique (p. 43).",
             "reference": "FSSC 22000 v7, partie 3, 6.2, p. 43"},
            {"q": "Une non-conformité doit être rédigée par rapport à :",
             "options": ["L'exigence la plus pertinente du référentiel (ISO 22000, norme PRP ou exigence additionnelle FSSC)",
                         "L'avis personnel de l'auditeur",
                         "Le souhait du client",
                         "Le nom du responsable du service"],
             "bonne": 0,
             "explication": "6.2 : la non-conformité est rattachée à l'exigence la plus pertinente, dans ISO 22000, la norme PRP ou les exigences additionnelles (p. 43).",
             "reference": "FSSC 22000 v7, partie 3, 6.2, p. 43"},
            {"q": "Le système FSSC 22000 autorise-t-il les « opportunités d'amélioration » dans le rapport ?",
             "options": ["Non : le référentiel ne les autorise pas",
                         "Oui, sans limite",
                         "Oui, mais seulement comme non-conformités",
                         "Oui, si le client le demande"],
             "bonne": 0,
             "explication": "6.2 : « The Scheme does not allow Opportunities for Improvement » (p. 43).",
             "reference": "FSSC 22000 v7, partie 3, 6.2, p. 43"},
        ],
        "sections": [
            {"type": "OFFICIEL", "titre": "Référence de la source",
             "texte": "FSSC 22000 v7, partie 3, 6.1 i) (p. 42) et 6.2 (p. 43).",
             "source_ref": "FSSC 22000 v7 partie 3 : 6.1 i) ; 6.2"},
            {"type": "EXPLICATION", "titre": "Écrire un constat juste",
             "texte": ("Le constat décrit l'écart par rapport à une exigence précise, sans juger la personne. "
                       "Le niveau de gravité dépend de l'effet de l'écart sur le système, pas du nombre d'écarts.")},
            _RELIRE,
        ],
    },
    {
        "id": "audit-actions-correctives",
        "module": "M7-5",
        "semaine": 32,
        "titre": "Actions correctives et suivi",
        "source_page": "FSSC 22000 v7, partie 3, 6.2.1 (p. 43), 6.2.2 (p. 43-44), 6.2.3 (p. 44) ; ISO 22000:2018, 10.1 (p. 46)",
        "objectifs": [
            "Connaître les délais de clôture des non-conformités mineures, majeures et critiques (6.2.1 à 6.2.3).",
            "Savoir ce qu'un plan d'action corrective doit contenir (cause racine, risques, mesures).",
        ],
        "questions": [
            {"q": "Pour une non-conformité mineure, le CB doit approuver le plan d'action corrective dans :",
             "options": ["28 jours civils après le dernier jour d'audit",
                         "Un an",
                         "Trois jours ouvrés",
                         "Six mois"],
             "bonne": 0,
             "explication": "6.2.1 2) : l'approbation intervient dans les 28 jours civils après le dernier jour d'audit (p. 43).",
             "reference": "FSSC 22000 v7, partie 3, 6.2.1 2), p. 43"},
            {"q": "Une non-conformité majeure doit être clôturée par l'organisme de certification dans :",
             "options": ["28 jours civils après le dernier jour de l'audit",
                         "90 jours",
                         "Au prochain audit seulement",
                         "Trois jours ouvrés"],
             "bonne": 0,
             "explication": "6.2.2 3) : la clôture doit intervenir dans les 28 jours civils après le dernier jour de l'audit (p. 43).",
             "reference": "FSSC 22000 v7, partie 3, 6.2.2 3), p. 43"},
            {"q": "Une non-conformité critique émise pendant un audit entraîne :",
             "options": ["La suspension du certificat dans les 3 jours ouvrés suivant son émission",
                         "Aucune conséquence si un plan est envoyé",
                         "Une simple mention dans le rapport",
                         "Une majoration de l'audit suivant uniquement"],
             "bonne": 0,
             "explication": "6.2.3 1) : le certificat est suspendu dans les 3 jours ouvrés de l'émission de la non-conformité critique (p. 44).",
             "reference": "FSSC 22000 v7, partie 3, 6.2.3 1), p. 44"},
        ],
        "sections": [
            {"type": "OFFICIEL", "titre": "Référence de la source",
             "texte": "FSSC 22000 v7, partie 3, 6.2.1 à 6.2.3 (p. 43 à 44) ; ISO 22000:2018, 10.1 (p. 46).",
             "source_ref": "FSSC 22000 v7 partie 3 : 6.2.1 à 6.2.3 ; ISO 22000:2018 10.1"},
            {"type": "EXPLICATION", "titre": "Les délais dépendent de la gravité",
             "texte": ("Plus l'écart touche le système, plus le délai est court et plus la conséquence est lourde. "
                       "Une action corrective traite la cause racine, pas seulement le symptôme.")},
            _RELIRE,
        ],
    },
    {
        "id": "audit-scenarios-simules",
        "module": "M7-6",
        "semaine": 33,
        "titre": "Scénarios pratiques simulés",
        "source_page": "FSSC 22000 v7, partie 3, 6.2 (p. 43), 6.2.2 (p. 43-44), 6.2.3 (p. 44)",
        "objectifs": [
            "Appliquer les règles de gravité et de délai à un cas simulé.",
            "Savoir reconnaître un écart critique à partir de son impact direct sur la sécurité des denrées.",
        ],
        "questions": [
            {"q": "[SIMULÉ, fictif] Une non-conformité majeure n'est pas clôturée 30 jours après la fin de l'audit, sans mesure temporaire acceptée. Selon 6.2.2 :",
             "options": ["Le certificat est suspendu ; si le délai de 28 jours est dépassé, l'audit Stage 2 complet est à refaire",
                         "Rien : 30 jours est acceptable",
                         "Un avertissement oral suffit",
                         "La non-conformité devient mineure après 30 jours"],
             "bonne": 0,
             "explication": "6.2.2 3) : le certificat est suspendu si la clôture n'intervient pas dans les 28 jours ; le dernier alinéa de 6.2.2 impose de refaire le Stage 2 complet (p. 43-44).",
             "reference": "FSSC 22000 v7, partie 3, 6.2.2 3) et dernier alinéa, p. 43-44"},
            {"q": "[SIMULÉ, fictif] Sur une ligne, le relevé de cuisson montre une température insuffisante, sans aucune action prise. Selon 6.2.3, il s'agit d'une non-conformité :",
             "options": ["Mineure : papier non signé",
                         "Pas une non-conformité",
                         "Critique : impact direct sur la sécurité, aucune action observée",
                         "Une opportunité d'amélioration"],
             "bonne": 2,
             "explication": "6.2.3 : une non-conformité critique est émise en cas de défaillance grave, d'impact direct sur la sécurité et d'absence d'action appropriée (p. 44).",
             "reference": "FSSC 22000 v7, partie 3, 6.2.3, p. 44"},
            {"q": "[SIMULÉ, fictif] Dans le même cas, le plan de cause racine et d'action corrective pour une non-conformité critique émise pendant l'audit doit parvenir au CB dans :",
             "options": ["14 jours civils après le dernier jour d'audit",
                         "28 jours civils",
                         "6 mois",
                         "Au prochain audit"],
             "bonne": 0,
             "explication": "6.2.3 2) : le plan est fourni au CB dans les 14 jours civils après le dernier jour d'audit (p. 44).",
             "reference": "FSSC 22000 v7, partie 3, 6.2.3 2), p. 44"},
        ],
        "sections": [
            {"type": "OFFICIEL", "titre": "Référence de la source",
             "texte": "FSSC 22000 v7, partie 3, 6.2 à 6.2.3 (p. 43 à 44).",
             "source_ref": "FSSC 22000 v7 partie 3 : 6.2 à 6.2.3"},
            {"type": "EXEMPLE", "titre": "Scénario simulé (fictif)",
             "texte": ("Ces cas sont inventés pour s'entraîner. Ils ne décrivent pas un audit réel ni une entreprise réelle. "
                       "Dans une biscuiterie fictive, un relevé de cuisson incomplet est traité comme une non-conformité critique.")},
            _RELIRE,
        ],
    },
]

# Leçons P7 : pas de clauses de la base ; le champ « clauses » reste vide.
for _lesson in AUDIT_LESSONS:
    _lesson.setdefault("clauses", [])
