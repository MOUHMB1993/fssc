"""Leçons P5 « ISO 22002-1:2025 et ISO 22002-100:2025 ». Phase E, lot P5.

Sources : textes anglais officiels (versions « en »), dossier « 2 docuemnt audite et reference FSSC22000 /
ISOTS 22002 2025 » :
- ISO 22002-100:2025, « 4-iso_22002-100_2025en.pdf » (28 pages) : exigences communes.
- ISO 22002-1:2025, « 1-iso_22002-1_2025en.pdf » (14 pages) : exigences de fabrication. La plupart de ses
  paragraphes disent « The requirements in ISO 22002-100 shall apply » : ils sont cités ici comme renvois.

Pages = numéros de page des PDF anglais. Les versions françaises machine-traduites du dossier (« Machine
Translated by Google ») ne sont pas utilisées comme source.

Applicabilité à la biscuiterie : à confirmer par l'auditeur. Chaque leçon porte une section A_VERIFIER.
Toutes les leçons restent en attente de revue humaine (EN_ATTENTE_REVUE).
"""

P5_NORME = "ISO 22002-1:2025 ; ISO 22002-100:2025"
P5_EDITION = "2025 (EN, texte officiel)"
P5_DOCUMENT = ("ISO 22002-1:2025 (EN) et ISO 22002-100:2025 (EN), dossier ISOTS 22002 2025 "
               "(1-iso_22002-1_2025en.pdf ; 4-iso_22002-100_2025en.pdf)")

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

_RENVOI_22002_1 = {
    "type": "EXPLICATION", "titre": "Renvois de ISO 22002-1",
    "texte": ("Dans ISO 22002-1, la plupart des paragraphes portant sur le site, les équipements, le personnel ou la "
              "défense renvoient à ISO 22002-100 (« The requirements in ISO 22002-100 shall apply »). Pour trouver "
              "l'exigence, il faut donc consulter ISO 22002-100."),
}

ISO22002_LESSONS = [
    {
        "id": "iso22002-presentation",
        "module": "M5-1",
        "semaine": 20,
        "titre": "Présentation des normes ISO 22002-1 et ISO 22002-100",
        "source_page": "ISO 22002-100, portée p. 7 ; ISO 22002-1, portée p. 6 et introduction p. 5 (texte anglais)",
        "objectifs": [
            "Situer ISO 22002-100 (exigences communes) et ISO 22002-1 (exigences de fabrication).",
            "Comprendre la relation entre ces deux normes et ISO 22000:2018, clause 8.2.",
        ],
        "questions": [
            {"q": "Quelle norme contient les exigences communes aux PRP de la chaîne d'approvisionnement alimentaire, d'aliments pour animaux et d'emballages ?",
             "options": ["ISO 22002-100:2025", "ISO 22000:2018 seule", "ISO 22002-1:2025 seule", "ISO 9001"],
             "bonne": 0,
             "explication": "ISO 22002-100:2025 précise les exigences communes des PRP dans toute la chaîne alimentaire, des aliments pour animaux et des emballages (portée, p. 7).",
             "reference": "ISO 22002-100:2025, portée, p. 7"},
            {"q": "Selon la portée de ISO 22002-1:2025, ses exigences s'appliquent :",
             "options": ["Uniquement à la fabrication de produits alimentaires",
                         "À la distribution et au transport seuls",
                         "Aux emballages uniquement", "Aux aliments pour animaux exclusivement"],
             "bonne": 0,
             "explication": "ISO 22002-1:2025 s'utilise avec ISO 22002-100 pour les PRP de la fabrication des aliments. Elle ne couvre pas les autres maillons de la chaîne (portée, p. 6).",
             "reference": "ISO 22002-1:2025, portée, p. 6"},
            {"q": "Quelle relation existe entre ISO 22000:2018 et les PRP ?",
             "options": ["ISO 22000 exige d'établir des PRP ; les normes ISO 22002 en détaillent les exigences",
                         "ISO 22002 remplace ISO 22000",
                         "ISO 22000 ne parle pas des PRP",
                         "Les PRP sont facultatifs avec ISO 22000"],
             "bonne": 0,
             "explication": "ISO 22000 impose les PRP (clause 8.2). ISO 22002-1 est destinée à être utilisée avec ISO 22000 et ISO 22002-100, sans reprendre les exigences d'ISO 22000 (introduction, p. 5).",
             "reference": "ISO 22002-1:2025, introduction, p. 5 ; ISO 22000:2018, 8.2"},
        ],
        "sections": [
            {"type": "OFFICIEL", "titre": "Référence de la source",
             "texte": "ISO 22002-100:2025, portée p. 7 ; ISO 22002-1:2025, portée p. 6 et introduction p. 5 (texte anglais officiel).",
             "source_ref": "ISO 22002-100:2025 p. 7 ; ISO 22002-1:2025 p. 5-6"},
            {"type": "EXPLICATION", "titre": "Deux normes, un seul ensemble",
             "texte": ("ISO 22002-100 contient les exigences communes. ISO 22002-1 précise les exigences de fabrication, "
                       "et renvoie pour la plupart de ses paragraphes à ISO 22002-100. Les deux s'utilisent ensemble, "
                       "avec ISO 22000:2018 qui impose la mise en place des PRP.")},
            _APPLICABILITE,
        ],
    },
    {
        "id": "iso22002-batiments",
        "module": "M5-2",
        "semaine": 21,
        "titre": "Bâtiments, aménagement et installations",
        "source_page": "ISO 22002-100, 4.3 (p. 10), 6.3 (p. 11), 6.5 (p. 12) ; ISO 22002-1, 4.3 et 6.3 (renvois, p. 7)",
        "objectifs": [
            "Identifier les exigences sur la construction, l'aménagement et l'implantation des locaux.",
            "Situer les exigences sur l'air, l'eau et l'éclairage.",
        ],
        "questions": [
            {"q": "Quel paragraphe de ISO 22002-100:2025 traite de la construction et de l'aménagement des locaux ?",
             "options": ["4.1", "4.2", "4.3", "5.4"],
             "bonne": 2,
             "explication": "Le paragraphe 4.3 traite de la construction et de l'aménagement (p. 10). Le 4.1 traite des limites du site, le 4.2 de l'environnement.",
             "reference": "ISO 22002-100:2025, 4.3, p. 10"},
            {"q": "Quel paragraphe de ISO 22002-100:2025 traite de l'air et de la ventilation ?",
             "options": ["6.1", "6.3", "6.5", "7.3"],
             "bonne": 1,
             "explication": "Le paragraphe 6.3 traite de l'air et de la ventilation : l'air ne doit pas circuler des zones contaminées vers les zones propres (p. 11).",
             "reference": "ISO 22002-100:2025, 6.3, p. 11"},
            {"q": "Quel paragraphe de ISO 22002-100:2025 traite de la lumière ?",
             "options": ["6.3", "6.4", "6.5", "7.5"],
             "bonne": 2,
             "explication": "Le paragraphe 6.5 traite de la lumière : un éclairage adapté à la nature de l'activité (p. 12).",
             "reference": "ISO 22002-100:2025, 6.5, p. 12"},
        ],
        "sections": [
            {"type": "OFFICIEL", "titre": "Référence de la source",
             "texte": "ISO 22002-100:2025, 4.3 (p. 10), 6.3 (p. 11), 6.5 (p. 12) ; ISO 22002-1:2025, 4.3 et 6.3 (renvois, p. 7).",
             "source_ref": "ISO 22002-100:2025 4.3 ; 6.3 ; 6.5 ; ISO 22002-1:2025 4.3 ; 6.3"},
            {"type": "EXPLICATION", "titre": "Ce que couvrent les paragraphes",
             "texte": ("Les paragraphes 4 et 5 de ISO 22002-100 traitent du site, de la construction, de l'aménagement et "
                       "du stockage. Le paragraphe 6 traite des utilités : eau, glace et vapeur, air, gaz comprimés et "
                       "lumière. ISO 22002-1 reprend ces sujets par des renvois vers ISO 22002-100.")},
            _RENVOI_22002_1,
            _APPLICABILITE,
        ],
    },
    {
        "id": "iso22002-equipements",
        "module": "M5-3",
        "semaine": 22,
        "titre": "Équipements, maintenance, déchets et transport",
        "source_page": "ISO 22002-100, 8.3 (p. 15), 9.1.1 (p. 15), 9.3.1 (p. 16), 11.3 (p. 18) ; ISO 22002-1, 8.3 et 11.3 (renvois, p. 9)",
        "objectifs": [
            "Savoir où sont traitées la conception et la maintenance des équipements.",
            "Identifier les exigences sur les conteneurs à déchets et sur le transport.",
        ],
        "questions": [
            {"q": "Quel paragraphe de ISO 22002-100:2025 traite des programmes de maintenance ?",
             "options": ["9.1.1", "9.2", "9.3.1", "11.3"],
             "bonne": 2,
             "explication": "Le paragraphe 9.3.1 précise ce que doivent contenir les programmes de maintenance, notamment pour les équipements qui touchent à la sécurité des denrées (p. 16). Le 9.1.1 traite de la conception hygiénique des équipements.",
             "reference": "ISO 22002-100:2025, 9.3.1, p. 16"},
            {"q": "Quel paragraphe de ISO 22002-100:2025 traite des conteneurs à déchets ?",
             "options": ["8.1", "8.2", "8.3", "9.3"],
             "bonne": 2,
             "explication": "Le paragraphe 8.3 exige des conteneurs à déchets en nombre et en capacité suffisants, vidés à intervalles appropriés (p. 15).",
             "reference": "ISO 22002-100:2025, 8.3, p. 15"},
            {"q": "Quel paragraphe de ISO 22002-100:2025 traite du transport ?",
             "options": ["10", "11.1", "11.3", "12.2"],
             "bonne": 2,
             "explication": "Le paragraphe 11.3 exige que les véhicules, moyens de transport et conteneurs protègent les produits contre les dommages et la contamination (p. 18).",
             "reference": "ISO 22002-100:2025, 11.3, p. 18"},
        ],
        "sections": [
            {"type": "OFFICIEL", "titre": "Référence de la source",
             "texte": "ISO 22002-100:2025, 8.3 (p. 15), 9.1.1 (p. 15), 9.3.1 (p. 16), 11.3 (p. 18) ; ISO 22002-1:2025, 8.3 et 11.3 (renvois, p. 9).",
             "source_ref": "ISO 22002-100:2025 8.3 ; 9.1.1 ; 9.3.1 ; 11.3 ; ISO 22002-1:2025 8.3 ; 11.3"},
            {"type": "EXPLICATION", "titre": "Équipements et maintenance",
             "texte": ("La norme demande que les équipements soient conçus pour l'hygiène, faciles à nettoyer et entretenir, "
                       "et maintenus selon des programmes définis. Ces programmes sont à établir selon le type "
                       "d'équipement et le risque.")},
            _RENVOI_22002_1,
            _APPLICABILITE,
        ],
    },
    {
        "id": "iso22002-personnel-hygiene",
        "module": "M5-4",
        "semaine": 23,
        "titre": "Personnel, hygiène et défense des aliments",
        "source_page": "ISO 22002-100, 14.4.3 (p. 20), 14.5 (p. 20), 16.2 et 16.3 (p. 22) ; ISO 22002-1, 14.5 et 16.2 (renvois, p. 12)",
        "objectifs": [
            "Situer les exigences sur l'état de santé du personnel et sur les vêtements de travail.",
            "Savoir où est traitée la défense des aliments, que FSSC 22000 v7 (2.5.3) renvoie à ISO 22002-100, clause 16.2.",
        ],
        "questions": [
            {"q": "Quel paragraphe de ISO 22002-100:2025 traite de l'état de santé du personnel ?",
             "options": ["14.2", "14.4", "14.5", "14.8"],
             "bonne": 2,
             "explication": "Le paragraphe 14.5 exige que la santé du personnel n'ait pas d'effet défavorable sur les produits, et prévoit des procédures pour les personnes malades (p. 20).",
             "reference": "ISO 22002-100:2025, 14.5, p. 20"},
            {"q": "Quel paragraphe de ISO 22002-100:2025 traite du port correct des vêtements de travail ?",
             "options": ["14.2", "14.3", "14.4.3", "14.6"],
             "bonne": 2,
             "explication": "Le paragraphe 14.4.3 exige que les vêtements de protection ou d'hygiène soient portés correctement et ne servent à aucun autre usage (p. 20).",
             "reference": "ISO 22002-100:2025, 14.4.3, p. 20"},
            {"q": "Quel paragraphe de ISO 22002-100:2025 traite de la défense des aliments ?",
             "options": ["16.1", "16.2", "16.3", "15"],
             "bonne": 1,
             "explication": "Le paragraphe 16.2 porte sur la défense des aliments : évaluation des menaces et mesures proportionnées (p. 22). Le 16.3 porte sur la fraude (même page).",
             "reference": "ISO 22002-100:2025, 16.2, p. 22"},
        ],
        "sections": [
            {"type": "OFFICIEL", "titre": "Référence de la source",
             "texte": "ISO 22002-100:2025, 14.4.3 (p. 20), 14.5 (p. 20), 16.2 et 16.3 (p. 22) ; ISO 22002-1:2025, 14.5 et 16.2 (renvois, p. 12).",
             "source_ref": "ISO 22002-100:2025 14.4.3 ; 14.5 ; 16.2 ; 16.3 ; ISO 22002-1:2025 14.5 ; 16.2"},
            {"type": "EXPLICATION", "titre": "Lien avec FSSC 22000 v7",
             "texte": ("FSSC 22000 v7, 2.5.3, renvoie à ISO 22002-100:2025, 16.2 pour la défense, et 2.5.4 à son 16.3 pour "
                       "la fraude. Les paragraphes 14 de ISO 22002-100 traitent du personnel.")},
            _RENVOI_22002_1,
            _APPLICABILITE,
        ],
    },
]

# Leçons issues des normes ISO 22002 : pas de clauses de la base ; le champ « clauses » reste vide.
for _lesson in ISO22002_LESSONS:
    _lesson.setdefault("clauses", [])
