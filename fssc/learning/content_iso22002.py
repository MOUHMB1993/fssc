"""Leçons P5 « ISO 22002-1:2025 et ISO 22002-100:2025 ». Phase E, lot P5.

Sources (PDF français, pages = numéros de page du fichier PDF) :
- ISO 22002-100:2025, « Programmes préalables en matière de sécurité alimentaire — Partie 100 », fichier
  « 5-iso_22002-100_2025FR.pdf » du dossier « 2 docuemnt audite et reference FSSC22000 / ISOTS 22002 2025 ».
- ISO 22002-1:2025, « Programmes préalables en matière de sécurité alimentaire — Partie 1 », fichier
  « 2-iso_22002-1_2025FR.pdf » du même dossier.
- FSSC 22000 version 7.0 (mai 2026), tableau 1 (PDF p. 10) : la sous-catégorie CIV (produits stables à température
  ambiante, dont biscuits) renvoie à ISO 22002-100:2025 et ISO 22002-1:2025.

Applicabilité à la biscuiterie : à confirmer par l'auditeur. Chaque leçon porte une section A_VERIFIER.
Toutes les leçons restent en attente de revue humaine (EN_ATTENTE_REVUE).
"""

P5_NORME = "ISO 22002-1:2025 ; ISO 22002-100:2025"
P5_EDITION = "2025 (FR)"
P5_DOCUMENT = "ISO 22002-1:2025 (FR) et ISO 22002-100:2025 (FR), dossier ISOTS 22002 2025"

P5_MODULES = [
    ("M5-1", "Présentation des normes ISO 22002-1 et ISO 22002-100"),
    ("M5-2", "Bâtiments, aménagement et installations"),
    ("M5-3", "Équipements, maintenance, déchets et transport"),
    ("M5-4", "Personnel, hygiène et défense des aliments"),
]

_APPLICABILITE = {
    "type": "A_VERIFIER", "titre": "Applicabilité à confirmer",
    "texte": ("La section 2.5 et le tableau 1 de FSSC 22000 v7 rattachent la sous-catégorie CIV (produits stables "
              "à température ambiante, dont biscuits) à ces deux normes. L'applicabilité de chaque exigence au site "
              "reste à confirmer avec l'auditeur : elle dépend des produits, des procédés et des locaux."),
}

ISO22002_LESSONS = [
    {
        "id": "iso22002-presentation",
        "module": "M5-1",
        "semaine": 20,
        "titre": "Présentation des normes ISO 22002-1 et ISO 22002-100",
        "source_page": "ISO 22002-100, portée p. 7 ; ISO 22002-1, portée p. 6 et introduction p. 5 (PDF FR)",
        "objectifs": [
            "Situer ISO 22002-100 (exigences communes) et ISO 22002-1 (exigences de fabrication).",
            "Comprendre la relation entre ces deux normes et ISO 22000:2018, clause 8.2.",
        ],
        "questions": [
            {"q": "Quelle norme contient les exigences communes aux PRP de la chaîne d'approvisionnement alimentaire, d'aliments pour animaux et d'emballages ?",
             "options": ["ISO 22002-100:2025", "ISO 22000:2018 seule", "ISO 22002-1:2025 seule", "ISO 9001"],
             "bonne": 0,
             "explication": "ISO 22002-100:2025 précise les exigences communes des PRP tout au long de la chaîne (portée, p. 7).",
             "reference": "ISO 22002-100:2025, portée, PDF FR p. 7"},
            {"q": "Selon la portée de ISO 22002-1:2025, ses exigences s'appliquent :",
             "options": ["Uniquement à la fabrication de produits alimentaires",
                         "À la distribution et au transport seuls",
                         "Aux emballages uniquement", "Aux aliments pour animaux exclusivement"],
             "bonne": 0,
             "explication": "ISO 22002-1:2025 précise les PRP pour la fabrication des aliments, en lien avec ISO 22002-100 (portée, p. 6).",
             "reference": "ISO 22002-1:2025, portée, PDF FR p. 6"},
            {"q": "Quelle relation existe entre ISO 22000:2018 et les PRP ?",
             "options": ["ISO 22000 exige d'établir des PRP ; les normes ISO 22002 en détaillent les exigences",
                         "ISO 22002 remplace ISO 22000",
                         "ISO 22000 ne parle pas des PRP",
                         "Les PRP sont facultatifs avec ISO 22000"],
             "bonne": 0,
             "explication": "ISO 22000 exige les PRP (clause 8.2) ; ISO 22002-1 est destinée à être utilisée avec ISO 22000:2018, 8.2 (introduction, p. 5).",
             "reference": "ISO 22002-1:2025, introduction, PDF FR p. 5 ; ISO 22000:2018, 8.2"},
        ],
        "sections": [
            {"type": "OFFICIEL", "titre": "Référence de la source",
             "texte": "ISO 22002-100:2025, portée p. 7 ; ISO 22002-1:2025, portée p. 6 (PDF français).",
             "source_ref": "ISO 22002-100:2025 p. 7 ; ISO 22002-1:2025 p. 5-6"},
            {"type": "EXPLICATION", "titre": "Deux normes, un seul ensemble",
             "texte": ("ISO 22002-100 contient les exigences communes ; ISO 22002-1 contient les exigences propres à la "
                       "fabrication. Les deux s'utilisent ensemble, avec ISO 22000:2018 qui en impose la mise en place.")},
            _APPLICABILITE,
        ],
    },
    {
        "id": "iso22002-batiments",
        "module": "M5-2",
        "semaine": 21,
        "titre": "Bâtiments, aménagement et installations",
        "source_page": "ISO 22002-1, §4 à §6 (p. 6-7) ; ISO 22002-100, §4 à §6 (p. 9-12) (PDF FR)",
        "objectifs": [
            "Identifier les exigences sur les limites, l'environnement et la construction des locaux.",
            "Situer les exigences sur l'air, l'eau et l'éclairage.",
        ],
        "questions": [
            {"q": "Quel paragraphe de ISO 22002-1:2025 traite de la construction et de l'aménagement ?",
             "options": ["4.1", "4.2", "4.3", "5.4"],
             "bonne": 2,
             "explication": "Le paragraphe 4.3 porte sur la construction et l'aménagement (PDF FR p. 7).",
             "reference": "ISO 22002-1:2025, 4.3, PDF FR p. 7"},
            {"q": "Quel paragraphe de ISO 22002-1:2025 traite de l'air et de la ventilation ?",
             "options": ["6.1", "6.3", "6.5", "7.3"],
             "bonne": 1,
             "explication": "Le paragraphe 6.3 porte sur l'air et la ventilation (PDF FR p. 7).",
             "reference": "ISO 22002-1:2025, 6.3, PDF FR p. 7"},
            {"q": "Quel paragraphe de ISO 22002-100:2025 traite de la lumière ?",
             "options": ["6.3", "6.4", "6.5", "7.5"],
             "bonne": 2,
             "explication": "Le paragraphe 6.5 porte sur la lumière (PDF FR p. 12).",
             "reference": "ISO 22002-100:2025, 6.5, PDF FR p. 12"},
        ],
        "sections": [
            {"type": "OFFICIEL", "titre": "Référence de la source",
             "texte": "ISO 22002-1:2025, §4 (p. 6-7) et §6.3 (p. 7) ; ISO 22002-100:2025, §4 à §6 (p. 9-12).",
             "source_ref": "ISO 22002-1:2025 §4 et §6 ; ISO 22002-100:2025 §4 à §6"},
            {"type": "EXPLICATION", "titre": "Ce que couvrent les paragraphes",
             "texte": ("Les paragraphes 4 et 5 traitent du site, de l'environnement, de la construction, de la disposition "
                       "des locaux et du stockage. Le paragraphe 6 traite de l'eau, de la vapeur, de l'air, de la lumière "
                       "et des gaz. Ce sont des exigences de fond, pas des procédures.")},
            _APPLICABILITE,
        ],
    },
    {
        "id": "iso22002-equipements",
        "module": "M5-3",
        "semaine": 22,
        "titre": "Équipements, maintenance, déchets et transport",
        "source_page": "ISO 22002-1, §8.3, §9, §11.3 (p. 9) ; ISO 22002-100, §9.1.1, §9.3.1, §11.3 (p. 15-18) (PDF FR)",
        "objectifs": [
            "Savoir où sont traitées la conception et la maintenance des équipements.",
            "Identifier les exigences sur les conteneurs à déchets et sur le transport.",
        ],
        "questions": [
            {"q": "Quel paragraphe de ISO 22002-100:2025 traite des programmes de maintenance ?",
             "options": ["9.1.1", "9.2", "9.3.1", "11.3"],
             "bonne": 2,
             "explication": "Le paragraphe 9.3.1 précise ce que doivent contenir les programmes de maintenance (PDF FR p. 16).",
             "reference": "ISO 22002-100:2025, 9.3.1, PDF FR p. 16"},
            {"q": "Quel paragraphe de ISO 22002-1:2025 traite des conteneurs à déchets ?",
             "options": ["8.1", "8.2", "8.3", "9.3"],
             "bonne": 2,
             "explication": "Le paragraphe 8.3 porte sur les conteneurs à déchets (PDF FR p. 9).",
             "reference": "ISO 22002-1:2025, 8.3, PDF FR p. 9"},
            {"q": "Quel paragraphe de ISO 22002-1:2025 traite du transport ?",
             "options": ["10", "11.1", "11.3", "12.2"],
             "bonne": 2,
             "explication": "Le paragraphe 11.3 porte sur le transport (PDF FR p. 9).",
             "reference": "ISO 22002-1:2025, 11.3, PDF FR p. 9"},
        ],
        "sections": [
            {"type": "OFFICIEL", "titre": "Référence de la source",
             "texte": "ISO 22002-1:2025, §8.3, §9 et §11.3 (p. 9) ; ISO 22002-100:2025, §9 et §11.3 (p. 15-18).",
             "source_ref": "ISO 22002-1:2025 §8.3, §9, §11.3 ; ISO 22002-100:2025 §9, §11.3"},
            {"type": "EXPLICATION", "titre": "Équipements et maintenance",
             "texte": ("La norme demande que les équipements soient adaptés à leur usage et maintenus par des programmes "
                       "définis. Ces programmes sont à établir selon le type d'équipement et le risque.")},
            _APPLICABILITE,
        ],
    },
    {
        "id": "iso22002-personnel-hygiene",
        "module": "M5-4",
        "semaine": 23,
        "titre": "Personnel, hygiène et défense des aliments",
        "source_page": "ISO 22002-1, §14 et §16 (p. 11-12) ; ISO 22002-100, §14 et §16 (p. 19-22) (PDF FR)",
        "objectifs": [
            "Situer les exigences sur l'état de santé du personnel et sur les vêtements de travail.",
            "Savoir où est traitée la défense des aliments, que FSSC 22000 v7 (2.5.3) renvoie à ISO 22002-100.",
        ],
        "questions": [
            {"q": "Quel paragraphe de ISO 22002-1:2025 traite de l'état de santé du personnel ?",
             "options": ["14.2", "14.4", "14.5", "14.8"],
             "bonne": 2,
             "explication": "Le paragraphe 14.5 porte sur l'état de santé (PDF FR p. 12).",
             "reference": "ISO 22002-1:2025, 14.5, PDF FR p. 12"},
            {"q": "Quel paragraphe de ISO 22002-100:2025 traite du port correct des vêtements de travail ?",
             "options": ["14.2", "14.4.1", "14.4.3", "14.6"],
             "bonne": 2,
             "explication": "Le paragraphe 14.4.3 exige que les vêtements de protection ou d'hygiène soient portés correctement (PDF FR p. 20).",
             "reference": "ISO 22002-100:2025, 14.4.3, PDF FR p. 20"},
            {"q": "Quel paragraphe de ISO 22002-1:2025 traite de la défense des aliments ?",
             "options": ["16.1", "16.2", "16.3", "17.2"],
             "bonne": 1,
             "explication": "Le paragraphe 16.2 porte sur la défense alimentaire ; le 16.3 porte sur la fraude (PDF FR p. 12).",
             "reference": "ISO 22002-1:2025, 16.2, PDF FR p. 12"},
        ],
        "sections": [
            {"type": "OFFICIEL", "titre": "Référence de la source",
             "texte": "ISO 22002-1:2025, §14 et §16 (p. 11-12) ; ISO 22002-100:2025, §14 et §16 (p. 19-22).",
             "source_ref": "ISO 22002-1:2025 §14, §16 ; ISO 22002-100:2025 §14, §16"},
            {"type": "EXPLICATION", "titre": "Lien avec FSSC 22000 v7",
             "texte": ("FSSC 22000 v7, 2.5.3 et 2.5.4, renvoie aux paragraphes 16.2 et 16.3 de ISO 22002-100:2025 pour la "
                       "défense et la fraude. Les paragraphes 14 de ISO 22002-1 et de ISO 22002-100 traitent du personnel.")},
            _APPLICABILITE,
        ],
    },
]

# Leçons issues des normes ISO 22002 : pas de clauses de la base ; le champ « clauses » reste vide.
for _lesson in ISO22002_LESSONS:
    _lesson.setdefault("clauses", [])
