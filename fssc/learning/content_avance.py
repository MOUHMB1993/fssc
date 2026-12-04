"""Leçons P6 « Management avancé de la sécurité des denrées ». Phase E, lot P6.

Source : ISO 22000:2018, version française (fichier « ISO 22000 v 2018 Fr.pdf » du dossier FSSC22000 2025).
Pages = numéros de page du fichier PDF, comme dans la table « clauses ». Les intitulés de clauses viennent de
cette table. Les formulations citées entre guillemets ont été relues dans le PDF ; les autres sont des
paraphrases, à relire.

La leçon s6-actions-revue (M6-1) est dans content.py et n'est pas modifiée ici.
Toutes les leçons restent en attente de revue humaine (EN_ATTENTE_REVUE).
"""

AVANCE_NORME = "ISO 22000:2018"
AVANCE_EDITION = "2018-06 (FR)"
AVANCE_DOCUMENT = "ISO 22000 v 2018 Fr.pdf (dossier FSSC22000 2025)"

AVANCE_MODULES = [
    ("M6-2", "Analyse des risques du système de management"),
    ("M6-3", "Maîtrise des changements"),
    ("M6-4", "Validation et vérification des mesures de maîtrise"),
    ("M6-5", "Surveillance, analyse et amélioration de la performance"),
    ("M6-6", "Retrait et rappel : pilotage et efficacité"),
]

_RELIRE = {
    "type": "A_VERIFIER", "titre": "À relire avant usage",
    "texte": ("Les paraphrases de cette leçon doivent être relues par un auditeur. Les pages citées sont celles du "
              "PDF français de l'ISO 22000:2018 utilisé par le projet."),
}

AVANCE_LESSONS = [
    {
        "id": "adv-analyse-risques-sms",
        "module": "M6-2",
        "semaine": 24,
        "titre": "Analyse des risques du système de management",
        "source_page": "ISO 22000:2018, 6.1 (p. 24) ; 8.5.2.2 à 8.5.2.4 (p. 35 à 36)",
        "objectifs": [
            "Situer la détermination des risques et opportunités du système (6.1).",
            "Enchaîner les étapes de l'analyse des dangers : identification, évaluation, sélection des mesures (8.5.2).",
        ],
        "questions": [
            {"q": "Selon ISO 22000:2018, 6.1, l'organisme doit déterminer les risques et opportunités :",
             "options": ["Qui peuvent affecter la capacité du système à atteindre ses résultats",
                         "Uniquement lors de l'audit de certification",
                         "Seulement pour les non-conformités passées",
                         "Uniquement pour les fournisseurs"],
             "bonne": 0,
             "explication": "6.1 : planifier les actions face aux risques et opportunités pour que le système atteigne ses résultats (p. 24).",
             "reference": "ISO 22000:2018, 6.1, p. 24"},
            {"q": "Dans l'analyse des dangers (8.5.2), quelle étape précède la sélection des mesures de maîtrise ?",
             "options": ["L'identification des dangers et la détermination des niveaux acceptables",
                         "La revue de direction",
                         "L'audit interne",
                         "L'étalonnage des instruments"],
             "bonne": 0,
             "explication": "8.5.2.2 (identification et niveaux acceptables) précède 8.5.2.3 (évaluation) et 8.5.2.4 (sélection et classement des mesures).",
             "reference": "ISO 22000:2018, 8.5.2.2 à 8.5.2.4, p. 35 à 36"},
            {"q": "L'évaluation des dangers (8.5.2.3) sert à :",
             "options": ["Décider si chaque danger identifié doit être maîtrisé, en tenant compte de sa probabilité et de sa gravité",
                         "Compter les lots expédiés",
                         "Remplacer la validation des mesures",
                         "Fixer les salaires du personnel"],
             "bonne": 0,
             "explication": "L'évaluation des dangers (8.5.2.3) juge la nécessité de maîtriser chaque danger ; elle s'appuie sur la probabilité et la gravité de ses effets.",
             "reference": "ISO 22000:2018, 8.5.2.3, p. 36"},
        ],
        "sections": [
            {"type": "OFFICIEL", "titre": "Référence de la source",
             "texte": "ISO 22000:2018, 6.1 (p. 24) ; 8.5.2.2 à 8.5.2.4 (p. 35 à 36), version française du projet.",
             "source_ref": "ISO 22000:2018 6.1 ; 8.5.2"},
            {"type": "EXPLICATION", "titre": "Du risque à la mesure",
             "texte": ("Le système part des risques et opportunités (6.1). L'analyse des dangers (8.5.2) traite ensuite les "
                       "dangers de chaque étape : identification, évaluation, puis choix des mesures de maîtrise.")},
            _RELIRE,
        ],
    },
    {
        "id": "adv-gestion-changements",
        "module": "M6-3",
        "semaine": 25,
        "titre": "Maîtrise des changements",
        "source_page": "ISO 22000:2018, 6.3 (p. 25) ; 8.6 (p. 39) ; 10.3 (p. 46)",
        "objectifs": [
            "Savoir qu'un changement du système est planifié et communiqué.",
            "Identifier les clauses qui mettent à jour les PRP, le plan de maîtrise et le système.",
        ],
        "questions": [
            {"q": "Selon ISO 22000:2018, 6.3, les modifications du système, y compris les changements de personnel, doivent être :",
             "options": ["Réalisées et communiquées de façon planifiée",
                         "Faites sans information préalable",
                         "Reportées à l'audit suivant",
                         "Décidées par le seul fournisseur"],
             "bonne": 0,
             "explication": "6.3 : « les modifications doivent être réalisées et communiquées de façon planifiée » (p. 25).",
             "reference": "ISO 22000:2018, 6.3, p. 25"},
            {"q": "Lors d'une modification, l'organisme doit prendre en compte, notamment :",
             "options": ["L'objectif de la modification et ses conséquences possibles",
                         "Uniquement son coût",
                         "Rien, si la modification semble mineure",
                         "L'avis du seul client"],
             "bonne": 0,
             "explication": "6.3 a) : l'objectif des modifications et leurs conséquences possibles (p. 25).",
             "reference": "ISO 22000:2018, 6.3 a), p. 25"},
            {"q": "Quel paragraphe traite de l'actualisation des informations spécifiant les PRP et le plan de maîtrise ?",
             "options": ["8.5", "8.6", "8.7", "8.8"],
             "bonne": 1,
             "explication": "8.6 : « Actualisation des informations spécifiant les PRP et le plan de maîtrise » (p. 39).",
             "reference": "ISO 22000:2018, 8.6, p. 39"},
        ],
        "sections": [
            {"type": "OFFICIEL", "titre": "Référence de la source",
             "texte": "ISO 22000:2018, 6.3 (p. 25), 8.6 (p. 39), 10.3 (p. 46).",
             "source_ref": "ISO 22000:2018 6.3 ; 8.6 ; 10.3"},
            {"type": "EXPLICATION", "titre": "Changer sans perdre la maîtrise",
             "texte": ("Un changement de produit, de procédé, de fournisseur ou de personnel peut créer un danger nouveau. "
                       "Il est évalué et planifié avant sa mise en œuvre, puis les PRP et le plan de maîtrise sont mis à jour.")},
            _RELIRE,
        ],
    },
    {
        "id": "adv-validation-mesures",
        "module": "M6-4",
        "semaine": 26,
        "titre": "Validation et vérification des mesures de maîtrise",
        "source_page": "ISO 22000:2018, 8.5.3 (p. 37) ; 8.7 (p. 39) ; 8.8 (p. 40)",
        "objectifs": [
            "Savoir qui valide une mesure de maîtrise et quand, selon 8.5.3.",
            "Distinguer la validation (avant) de la vérification (après).",
        ],
        "questions": [
            {"q": "Selon ISO 22000:2018, 8.5.3, qui valide les mesures de maîtrise ?",
             "options": ["L'équipe chargée de la sécurité des denrées alimentaires",
                         "Le seul client",
                         "Le fournisseur de l'équipement",
                         "Personne : la validation est facultative"],
             "bonne": 0,
             "explication": "8.5.3 : « L'équipe chargée de la sécurité des denrées alimentaires doit valider… » (p. 37).",
             "reference": "ISO 22000:2018, 8.5.3, p. 37"},
            {"q": "Quand la validation des mesures de maîtrise doit-elle être réalisée ?",
             "options": ["Après leur mise en œuvre",
                         "Avant leur mise en œuvre",
                         "Uniquement lors de l'audit de certification",
                         "Jamais, si la mesure existe déjà"],
             "bonne": 1,
             "explication": "8.5.3 : cette validation « doit être réalisée avant la mise en œuvre » des mesures (p. 37).",
             "reference": "ISO 22000:2018, 8.5.3, p. 37"},
            {"q": "Quel paragraphe traite de la vérification relative aux PRP et au plan de maîtrise des dangers ?",
             "options": ["8.5.4", "8.7", "8.8", "8.9"],
             "bonne": 2,
             "explication": "8.8 : « Vérification relative aux PRP et au plan de maîtrise des dangers » (p. 40).",
             "reference": "ISO 22000:2018, 8.8, p. 40"},
        ],
        "sections": [
            {"type": "OFFICIEL", "titre": "Référence de la source",
             "texte": "ISO 22000:2018, 8.5.3 (p. 37), 8.7 (p. 39), 8.8 (p. 40).",
             "source_ref": "ISO 22000:2018 8.5.3 ; 8.7 ; 8.8"},
            {"type": "EXPLICATION", "titre": "Valider puis vérifier",
             "texte": ("La validation démontre, avant mise en œuvre, qu'une mesure permet d'atteindre le niveau de maîtrise "
                       "prévu. La vérification (8.8) contrôle ensuite, en routine, que les PRP et le plan fonctionnent.")},
            _RELIRE,
        ],
    },
    {
        "id": "adv-indicateurs",
        "module": "M6-5",
        "semaine": 27,
        "titre": "Surveillance, analyse et amélioration de la performance",
        "source_page": "ISO 22000:2018, 9.1.2 (p. 43) ; 9.3.2 (p. 45) ; 10.2 (p. 46)",
        "objectifs": [
            "Situer l'analyse et l'évaluation des résultats de surveillance (9.1.2).",
            "Relier la revue de direction et l'amélioration continue (9.3.2 et 10.2).",
        ],
        "questions": [
            {"q": "Quel paragraphe traite de l'analyse et de l'évaluation des résultats de surveillance et de mesure ?",
             "options": ["9.1.1", "9.1.2", "9.2", "10.2"],
             "bonne": 1,
             "explication": "9.1.2 : « Analyse et évaluation » (p. 43).",
             "reference": "ISO 22000:2018, 9.1.2, p. 43"},
            {"q": "Quel paragraphe traite de l'amélioration continue ?",
             "options": ["10.1", "10.2", "10.3", "9.3"],
             "bonne": 1,
             "explication": "10.2 : « Amélioration continue » (p. 46).",
             "reference": "ISO 22000:2018, 10.2, p. 46"},
            {"q": "Quel paragraphe précise les éléments d'entrée de la revue de direction ?",
             "options": ["9.3.1", "9.3.2", "9.3.3", "9.2"],
             "bonne": 1,
             "explication": "9.3.2 : « Éléments d'entrée de la revue de direction » (p. 45). Le 9.3.3 traite des éléments de sortie.",
             "reference": "ISO 22000:2018, 9.3.2, p. 45"},
        ],
        "sections": [
            {"type": "OFFICIEL", "titre": "Référence de la source",
             "texte": "ISO 22000:2018, 9.1.2 (p. 43), 9.3.2 (p. 45), 10.2 (p. 46).",
             "source_ref": "ISO 22000:2018 9.1.2 ; 9.3.2 ; 10.2"},
            {"type": "EXPLICATION", "titre": "Choisir ce qu'on suit",
             "texte": ("La norme demande d'analyser et d'évaluer les résultats, pas une liste d'indicateurs imposée. "
                       "L'organisme choisit les indicateurs et les tendances utiles à sa sécurité des denrées, et les présente à la revue de direction.")},
            {"type": "EXEMPLE", "titre": "Exemple pédagogique (fictif)",
             "texte": ("Dans une biscuiterie fictive, la tendance des résultats de nettoyage est présentée à la revue de direction, "
                       "qui décide d'une action d'amélioration.")},
            _RELIRE,
        ],
    },
    {
        "id": "adv-retrait-rappel",
        "module": "M6-6",
        "semaine": 28,
        "titre": "Retrait et rappel : pilotage et efficacité",
        "source_page": "ISO 22000:2018, 8.9.4 (p. 40 à 42) ; 8.9.5 (p. 42) ; FSSC 22000 v7, 2.5.17 (PDF p. 25)",
        "objectifs": [
            "Savoir ce que la norme exige pour le retrait et le rappel d'un lot (8.9.5).",
            "Distinguer le devenir des produits potentiellement dangereux (8.9.4) du rappel (8.9.5).",
        ],
        "questions": [
            {"q": "Selon ISO 22000:2018, 8.9.5, l'organisme doit pouvoir garantir le retrait/rappel :",
             "options": ["Dans un délai raisonnable de tout lot de produits finis identifié comme potentiellement dangereux",
                         "Uniquement après une plainte client",
                         "Pour les seules matières premières",
                         "Dans un délai de dix ans"],
             "bonne": 0,
             "explication": "8.9.5 : retrait/rappel « dans un délai raisonnable de tout lot de produits finis ayant été identifié comme potentiellement dangereux » (p. 42).",
             "reference": "ISO 22000:2018, 8.9.5, p. 42"},
            {"q": "Qui doit être désigné pour lancer et mettre en œuvre le retrait/rappel ?",
             "options": ["Des personnes compétentes investies de l'autorité pour le lancer et le mettre en œuvre",
                         "Le plus jeune employé de l'équipe",
                         "Le fournisseur de matières premières",
                         "Personne : la décision est automatique"],
             "bonne": 0,
             "explication": "8.9.5 : l'organisme nomme les personnes compétentes investies de l'autorité de lancer et mettre en œuvre le retrait/rappel (p. 42).",
             "reference": "ISO 22000:2018, 8.9.5, p. 42"},
            {"q": "Quel paragraphe traite du devenir des produits potentiellement dangereux (évaluation pour la libération, produits non conformes) ?",
             "options": ["8.9.1", "8.9.2", "8.9.4", "8.9.5"],
             "bonne": 2,
             "explication": "8.9.4 : « Devenir des produits potentiellement dangereux » (p. 40 à 42). Des informations documentées sur le devenir des produits non conformes sont conservées (p. 42).",
             "reference": "ISO 22000:2018, 8.9.4, p. 40 à 42"},
        ],
        "sections": [
            {"type": "OFFICIEL", "titre": "Référence de la source",
             "texte": "ISO 22000:2018, 8.9.4 (p. 40 à 42) et 8.9.5 (p. 42) ; FSSC 22000 v7, 2.5.17 (PDF p. 25).",
             "source_ref": "ISO 22000:2018 8.9.4 ; 8.9.5 ; FSSC 22000 v7 2.5.17"},
            {"type": "EXPLICATION", "titre": "Du produit non conforme au rappel",
             "texte": ("Un produit potentiellement dangereux est d'abord évalué (8.9.4). Si un lot de produits finis déjà sorti "
                       "doit être retiré, la norme demande de pouvoir le faire dans un délai raisonnable (8.9.5). "
                       "FSSC 22000 v7, 2.5.17 b), impose d'informer l'organisme de certification dans les 3 jours ouvrés pour un rappel public.")},
            _RELIRE,
        ],
    },
]

# Leçons issues de l'ISO 22000:2018 : pas de clauses de la base dans le champ « clauses ».
for _lesson in AVANCE_LESSONS:
    _lesson.setdefault("clauses", [])
