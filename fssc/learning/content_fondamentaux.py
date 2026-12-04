"""Leçons P1 « Fondamentaux de la sécurité des denrées ». Phase E, lot P1.

Sources :
- CXC 1-1969 (Principes généraux d'hygiène alimentaire, révision 2022), fichier « CXC_001f2022.pdf »
  du dossier de veille réglementaire. Pages = numéros imprimés (le PDF est décalé de 6 pages).
- Guidance Document « Food Safety and Quality Culture », FSSC 22000 version 6 (juillet 2023), fichier du
  dossier 13-ISO 22000. Cette version du guide doit être confrontée à la version 7 du référentiel.

Le contenu ne reprend pas les leçons détaillées de P2 (HACCP) ni de P4 (FSSC 2.5) : il pose les notions.
Toutes les leçons restent en attente de revue humaine (EN_ATTENTE_REVUE).
"""

CODEX_NORME = "CXC 1-1969"
CODEX_EDITION = "révision 2022"
CODEX_DOCUMENT = "CXC_001f2022.pdf (Principes généraux d'hygiène alimentaire)"
GUIDE_CULTURE_DOCUMENT = "Guidance Document Food Safety and Quality Culture, FSSC 22000 v6 (2023)"

FONDAMENTAUX_LESSONS = [
    {
        "id": "fund-dangers",
        "module": "M1-1",
        "semaine": 1,
        "titre": "Dangers biologiques, chimiques et physiques",
        "source_page": "p. 6-7 (définitions) ; p. 9 (§7)",
        "objectifs": [
            "Définir un danger et un contaminant au sens du Codex.",
            "Classer un danger en biologique, chimique ou physique.",
        ],
        "questions": [
            {"q": "Selon le Codex, qu'est-ce qu'un danger ?",
             "options": ["Une saleté visible", "Un agent biologique, chimique ou physique présent dans l'aliment, pouvant avoir un effet nocif sur la santé",
                         "Un défaut de goût", "Une date limite dépassée"],
             "bonne": 1,
             "explication": "La définition du danger est donnée à la page 7 du Codex.",
             "reference": "CXC 1-1969, §6 Définitions, p. 7"},
            {"q": "Un contaminant, selon le Codex, est :",
             "options": ["Un ingrédient ajouté volontairement", "Un agent biologique, chimique ou physique, un corps étranger ou une substance non ajouté intentionnellement",
                         "Un additif autorisé", "Un emballage"],
             "bonne": 1,
             "explication": "La définition du contaminant (p. 6) insiste sur le fait qu'il n'a pas été ajouté intentionnellement.",
             "reference": "CXC 1-1969, §6 Définitions, p. 6"},
            {"q": "Quelles sources de dangers la section 7 associe-t-elle aux BPH ?",
             "options": ["Seulement la livraison", "Les personnes qui manipulent les aliments, les matières premières, le nettoyage, le stockage et la présentation",
                         "Seulement la cuisson", "Seulement l'emballage"],
             "bonne": 1,
             "explication": "La section 7 cite ces sources de dangers à gérer par les BPH (p. 9).",
             "reference": "CXC 1-1969, §7, p. 9"},
        ],
        "sections": [
            {"type": "OFFICIEL", "titre": "Référence de la source",
             "texte": "CXC 1-1969 (révision 2022), définitions p. 6-7 et section 7, p. 9.",
             "source_ref": "CXC 1-1969, §6 et §7, p. 6-9"},
            {"type": "EXPLICATION", "titre": "Trois familles de dangers",
             "texte": ("Un danger biologique vient des micro-organismes (bactéries, virus, parasites). Un danger chimique "
                       "vient de substances (résidus, produits de nettoyage, allergènes). Un danger physique est un corps "
                       "étranger (verre, métal, plastique, bois). Ces catégories servent à l'analyse des dangers de P2.")},
            {"type": "RECOMMANDATION", "titre": "Commencer par une liste simple",
             "texte": ("Pour chaque produit, lister les dangers possibles dans les trois familles avant de chercher les "
                       "mesures. Cette liste est reprise dans l'analyse des dangers (leçon haccp-identification-dangers).")},
            {"type": "EXEMPLE", "titre": "Exemple pédagogique (fictif)",
             "texte": ("Dans une biscuiterie fictive, la farine peut porter des micro-organismes (biologique), un résidu "
                       "de produit de nettoyage (chimique) et un fragment de sac ou de métal (physique).")},
            {"type": "A_VERIFIER", "titre": "À relire avant usage",
             "texte": "Les exemples sont pédagogiques. La liste réelle des dangers dépend de chaque produit et de chaque site."},
        ],
    },
    {
        "id": "fund-allergenes",
        "module": "M1-2",
        "semaine": 2,
        "titre": "Introduction aux dangers allergènes",
        "source_page": "p. 6 (définition) ; p. 26 (§13.1.1) ; p. 33 (§14)",
        "objectifs": [
            "Définir le contact croisé avec un allergène.",
            "Comprendre pourquoi l'information sur les allergènes est une exigence de sécurité.",
        ],
        "questions": [
            {"q": "Qu'est-ce qu'un contact croisé avec un allergène ?",
             "options": ["Un ingrédient allergène déclaré dans la recette",
                         "L'incorporation accidentelle d'un allergène dans un aliment qui ne doit pas le contenir",
                         "Une allergie du personnel", "Un test d'allergie en laboratoire"],
             "bonne": 1,
             "explication": "La définition figure à la page 6 du Codex.",
             "reference": "CXC 1-1969, §6 Définitions, p. 6"},
            {"q": "Pourquoi les informations sur les allergènes sont-elles essentielles selon la section 14 ?",
             "options": ["Pour l'esthétique de l'étiquette",
                         "Parce qu'une information insuffisante peut causer des maladies, voire la mort, chez les consommateurs allergiques",
                         "Pour simplifier le stock", "Pour réduire le prix"],
             "bonne": 1,
             "explication": "La justification de la section 14 (p. 33) le dit expressément.",
             "reference": "CXC 1-1969, §14, p. 33"},
            {"q": "Selon la section 14, quand faut-il informer sur la présence d'allergènes sur l'étiquette ?",
             "options": ["Seulement pour les allergènes ajoutés volontairement",
                         "Quand l'allergène est un ingrédient, ou lorsque le contact croisé ne peut pas être exclu",
                         "Jamais", "Seulement pour les produits exportés"],
             "bonne": 1,
             "explication": "La section 14.3 (p. 33) demande ces deux cas.",
             "reference": "CXC 1-1969, §14.3, p. 33"},
        ],
        "sections": [
            {"type": "OFFICIEL", "titre": "Référence de la source",
             "texte": "CXC 1-1969 (révision 2022), définition p. 6 ; description des produits, p. 26 ; section 14, p. 33.",
             "source_ref": "CXC 1-1969, §6, §13.1.1 et §14, p. 6-33"},
            {"type": "EXPLICATION", "titre": "Un allergène n'est pas seulement un ingrédient",
             "texte": ("Un allergène peut entrer dans un produit comme ingrédient, ou par contact croisé : une ligne, un "
                       "outil ou un lot précédent peuvent le transporter. L'information doit couvrir les deux cas.")},
            {"type": "RECOMMANDATION", "titre": "Une liste d'allergènes par produit",
             "texte": ("Tenir pour chaque produit la liste des allergènes présents, et ceux dont le contact croisé ne peut "
                       "être exclu. Relier cette liste à l'étiquetage et aux procédures de nettoyage.")},
            {"type": "EXEMPLE", "titre": "Exemple pédagogique (fictif)",
             "texte": ("Une gaufrette fictive contient du lait. La même ligne fabrique une crème sans lait. Sans nettoyage "
                       "entre les deux, le contact croisé doit être mentionné sur l'étiquette.")},
            {"type": "A_VERIFIER", "titre": "À relire avant usage",
             "texte": ("La liste des allergènes à déclarer dépend de la réglementation du pays de vente : à vérifier avant usage. "
                       "Le détail des exigences est traité en P4 (leçon s5-allergenes-tracabilite).")},
        ],
    },
    {
        "id": "fund-bph-ghp",
        "module": "M1-3",
        "semaine": 3,
        "titre": "Bonnes pratiques d'hygiène (BPH / GHP)",
        "source_page": "p. 6 (définition) ; p. 9-10 (§7) ; p. 25-26 (§12)",
        "objectifs": [
            "Définir les BPH et leur rôle dans la maîtrise des dangers.",
            "Citer les sources de dangers que les BPH gèrent.",
        ],
        "questions": [
            {"q": "Selon le Codex, les BPH sont :",
             "options": ["Des mesures appliquées seulement au produit fini",
                         "Des mesures et conditions fondamentales, à chaque étape de la chaîne, pour fournir des aliments sûrs et salubres",
                         "Des contrôles réalisés uniquement par l'autorité", "Des règles de comptabilité"],
             "bonne": 1,
             "explication": "La définition figure à la page 6 du Codex.",
             "reference": "CXC 1-1969, §6 Définitions, p. 6"},
            {"q": "Parmi ces sources, laquelle la section 7 présente-t-elle comme maîtrisée par les BPH ?",
             "options": ["La maîtrise de la qualité de l'eau", "La maîtrise du prix des matières premières",
                         "La maîtrise du nombre de clients", "La maîtrise des horaires du personnel"],
             "bonne": 0,
             "explication": "La section 7 (p. 9) cite la qualité de l'eau, la contamination fécale, l'hygiène des manipulateurs et le nettoyage.",
             "reference": "CXC 1-1969, §7, p. 9"},
            {"q": "Que faut-il faire si les BPH ne suffisent pas à maîtriser les dangers significatifs ?",
             "options": ["Rien : les BPH suffisent toujours",
                         "Élaborer et mettre en œuvre un système HACCP",
                         "Arrêter la production", "Supprimer les contrôles"],
             "bonne": 1,
             "explication": "La section 7 (p. 10) renvoie au système HACCP dans ce cas.",
             "reference": "CXC 1-1969, §7, p. 10"},
        ],
        "sections": [
            {"type": "OFFICIEL", "titre": "Référence de la source",
             "texte": "CXC 1-1969 (révision 2022), définition des BPH p. 6 ; section 7, p. 9-10 ; section 12, p. 25-26.",
             "source_ref": "CXC 1-1969, §6, §7 et §12, p. 6-26"},
            {"type": "EXPLICATION", "titre": "Les BPH, fondation du système",
             "texte": ("Les BPH créent les conditions de base : eau, hygiène du personnel, nettoyage, locaux. Elles réduisent la "
                       "probabilité de nombreux dangers. Lorsqu'un danger reste significatif, elles ne suffisent plus seules "
                       "et un plan HACCP est nécessaire.")},
            {"type": "RECOMMANDATION", "titre": "Une attention accrue si nécessaire",
             "texte": ("Certaines BPH sont plus importantes pour la sécurité : nettoyage plus méticuleux d'un hachoir, "
                       "surveillance et vérification renforcées. Les identifier dans l'évaluation des BPH (§13.1.3).")},
            {"type": "EXEMPLE", "titre": "Exemple pédagogique (fictif)",
             "texte": ("Dans une gaufretterie fictive, le lavage des mains à l'entrée de la zone de fabrication est une BPH. "
                       "Un contrôle hebdomadaire de sa réalisation est une vérification.")},
            {"type": "A_VERIFIER", "titre": "À relire avant usage",
             "texte": "Les BPH détaillées (locaux, équipements, nettoyage) sont décrites en section 9 et suivantes : non traitées ici."},
        ],
    },
    {
        "id": "fund-gmp",
        "module": "M1-4",
        "semaine": 4,
        "titre": "Bonnes pratiques de fabrication (GMP)",
        "source_page": "p. 8 (définition du programme prérequis) ; p. 9 (§7) ; p. 25 (§13)",
        "objectifs": [
            "Situer les bonnes pratiques de fabrication dans les programmes prérequis.",
            "Comprendre la maîtrise des opérations de fabrication.",
        ],
        "questions": [
            {"q": "Selon la définition du Codex, un programme prérequis comprend :",
             "options": ["Seulement la formation",
                         "Les BPH, les bonnes pratiques agricoles et les bonnes pratiques de fabrication, avec la formation et la traçabilité",
                         "Uniquement les audits clients", "La comptabilité"],
             "bonne": 1,
             "explication": "La définition figure à la page 8 du Codex.",
             "reference": "CXC 1-1969, §6 Définitions (programme prérequis), p. 8"},
            {"q": "Les BPH doivent-elles être adaptées au secteur et au produit ?",
             "options": ["Non, une seule règle pour tous",
                         "Oui : elles s'appliquent avec les codes spécifiques du secteur et du produit",
                         "Seulement pour les exportations", "Jamais"],
             "bonne": 1,
             "explication": "La section 7 (p. 9) indique que les BPH s'appliquent avec les codes spécifiques.",
             "reference": "CXC 1-1969, §7, p. 9"},
            {"q": "Quels aspects la maîtrise des opérations (section 13) couvre-t-elle ?",
             "options": ["Seulement le prix de vente",
                         "Les critères pour les matières premières, la production, la distribution et l'utilisation finale, avec des systèmes de maîtrise",
                         "Aucun critère", "Seulement l'emballage"],
             "bonne": 1,
             "explication": "Les objectifs de la section 13 (p. 25) précisent ces éléments.",
             "reference": "CXC 1-1969, §13, p. 25"},
        ],
        "sections": [
            {"type": "OFFICIEL", "titre": "Référence de la source",
             "texte": "CXC 1-1969 (révision 2022), définition du programme prérequis p. 8 ; section 7, p. 9 ; section 13, p. 25.",
             "source_ref": "CXC 1-1969, §6, §7 et §13, p. 8-25"},
            {"type": "EXPLICATION", "titre": "Fabriquer en maîtrisant chaque opération",
             "texte": ("Les bonnes pratiques de fabrication organisent la production : matières premières conformes, "
                       "procédés maîtrisés, distribution contrôlée. Le Codex les regroupe avec les BPH dans les programmes prérequis.")},
            {"type": "RECOMMANDATION", "titre": "Décrire le produit et le procédé",
             "texte": ("Décrire chaque produit et chaque procédé, puis examiner si les bonnes pratiques de fabrication suffisent. "
                       "C'est le point de départ de la section 13.")},
            {"type": "EXEMPLE", "titre": "Exemple pédagogique (fictif)",
             "texte": ("Une biscuiterie fictive définit un critère de réception pour la farine (absence d'insectes, certificat "
                       "fournisseur) avant de la mettre en production.")},
            {"type": "A_VERIFIER", "titre": "À relire avant usage",
             "texte": ("Le Codex CXC 1-1969 ne développe pas tout le détail des bonnes pratiques de fabrication : les "
                       "codes spécifiques du secteur sont à obtenir avant de rédiger une leçon plus détaillée.")},
        ],
    },
    {
        "id": "fund-prp",
        "module": "M1-5",
        "semaine": 5,
        "titre": "Programmes prérequis (PRP) : notions",
        "source_page": "p. 8 (définition) ; p. 9-10 (§7) ; p. 27 (§13.1.3)",
        "objectifs": [
            "Définir un programme prérequis et son rôle de fondation du HACCP.",
            "Savoir quand une BPH demande une attention accrue.",
        ],
        "questions": [
            {"q": "Un programme prérequis offre :",
             "options": ["Les conditions de base environnementales et fonctionnelles qui posent les fondations du HACCP",
                         "La liste des CCP", "Les limites critiques", "Le plan de vente"],
             "bonne": 0,
             "explication": "La définition (p. 8) présente les PRP comme les fondations du système HACCP.",
             "reference": "CXC 1-1969, §6 Définitions, p. 8"},
            {"q": "Quand le Codex demande-t-il d'examiner si les BPH suffisent ?",
             "options": ["Jamais",
                         "Après avoir établi les descriptions des produits et des procédés",
                         "Uniquement après un rappel", "Une fois par an seulement"],
             "bonne": 1,
             "explication": "La section 13.1.3 (p. 27) place cet examen après les descriptions.",
             "reference": "CXC 1-1969, §13.1.3, p. 27"},
            {"q": "Que faire si une BPH est particulièrement importante pour la sécurité ?",
             "options": ["La supprimer", "Lui accorder une attention accrue : nettoyage plus méticuleux, surveillance et vérification renforcées",
                         "La confier au client", "Ne rien faire"],
             "bonne": 1,
             "explication": "La section 7 (p. 9) donne cet exemple de nettoyage plus méticuleux et de vérification renforcée.",
             "reference": "CXC 1-1969, §7, p. 9"},
        ],
        "sections": [
            {"type": "OFFICIEL", "titre": "Référence de la source",
             "texte": "CXC 1-1969 (révision 2022), définition du programme prérequis p. 8 ; section 7, p. 9-10 ; section 13.1.3, p. 27.",
             "source_ref": "CXC 1-1969, §6, §7 et §13.1.3, p. 8-27"},
            {"type": "EXPLICATION", "titre": "Pourquoi des PRP avant le HACCP",
             "texte": ("Le HACCP se concentre sur les dangers significatifs. Les PRP réduisent le nombre de dangers qui "
                       "arrivent jusqu'au plan HACCP. Sans PRP solides, le plan HACCP devient difficile à tenir.")},
            {"type": "RECOMMANDATION", "titre": "Une liste de PRP par site",
             "texte": ("Lister les PRP du site (eau, nettoyage, hygiène du personnel, maintenance, traçabilité) et leur "
                       "responsable. Les vérifier avant d'entreprendre le plan HACCP.")},
            {"type": "EXEMPLE", "titre": "Exemple pédagogique (fictif)",
             "texte": ("Dans une entreprise fictive, le nettoyage d'une trancheuse est un PRP renforcé, avec une fiche "
                       "signée après chaque passage.")},
            {"type": "A_VERIFIER", "titre": "À relire avant usage",
             "texte": ("La clause ISO 22000 8.2 (programmes prérequis) est à relire dans le texte officiel avant de "
                       "compléter cette leçon.")},
        ],
    },
    {
        "id": "fund-culture",
        "module": "M1-6",
        "semaine": 6,
        "titre": "Culture de sécurité des aliments : introduction",
        "source_page": "p. 5-6 (Codex, §5) ; guide FSSC 22000 v6, p. 2",
        "objectifs": [
            "Définir la culture de sécurité des aliments.",
            "Connaître le rôle de la direction et les éléments minimaux de la clause 2.5.8.",
        ],
        "questions": [
            {"q": "Selon le guide FSSC, la culture de sécurité des aliments est :",
             "options": ["Des valeurs, croyances et normes partagées qui influencent les comportements face à la sécurité des aliments",
                         "Une liste de procédures écrites", "Le budget qualité", "Le certificat du personnel"],
             "bonne": 0,
             "explication": "La définition reprise par le guide (p. 2) vient du GFSI.",
             "reference": "Guide FSSC 22000 v6 (2023), §1, p. 2"},
            {"q": "Quels éléments minimaux la clause additionnelle 2.5.8 demande-t-elle ?",
             "options": ["Communication, formation, retour des employés, mesure de la performance",
                         "Prix, délais, stocks, transport",
                         "Audit externe, rappel, étiquetage, paiement",
                         "Nombre d'employés, horaires, primes, congés"],
             "bonne": 0,
             "explication": "La clause 2.5.8 a) de la version 7 (p. 22) liste ces quatre éléments.",
             "reference": "FSSC 22000 v7, 2.5.8 a), p. 22"},
            {"q": "Selon le Codex, que doit faire la direction pour l'hygiène alimentaire ?",
             "options": ["Ignorer les écarts pour éviter la panique",
                         "Assurer une communication claire, y compris sur les écarts, et fournir des ressources suffisantes",
                         "Déléguer toute responsabilité à un sous-traitant", "Réduire la formation"],
             "bonne": 1,
             "explication": "La section 5 du Codex (p. 5-6) énumère ces responsabilités de la direction.",
             "reference": "CXC 1-1969, §5, p. 5-6"},
        ],
        "sections": [
            {"type": "OFFICIEL", "titre": "Référence de la source",
             "texte": "CXC 1-1969 (révision 2022), section 5, p. 5-6 ; guide FSSC 22000 v6 (2023), §1 à §3, p. 2.",
             "source_ref": "CXC 1-1969, §5, p. 5-6 ; guide FSSC v6, p. 2"},
            {"type": "EXPLICATION", "titre": "Des comportements, pas seulement des documents",
             "texte": ("La culture se voit dans les gestes : un opérateur signale un écart sans crainte, un chef d'équipe "
                       "explique pourquoi une règle existe. Le référentiel demande que la direction s'engage à la faire vivre.")},
            {"type": "RECOMMANDATION", "titre": "Mesurer la culture",
             "texte": ("Choisir quelques indicateurs simples (signalements d'écarts, participation aux formations, retours "
                       "du terrain) et les présenter à la revue de direction.")},
            {"type": "EXEMPLE", "titre": "Exemple pédagogique (fictif)",
             "texte": ("Dans une biscuiterie fictive, un opérateur signale un défaut de joint sur une chaîne. La direction "
                       "remercie, traite le défaut et communique la suite à l'équipe.")},
            {"type": "A_VERIFIER", "titre": "À relire avant usage",
             "texte": ("Le guide consulté est la version 6 (2023) : il faut vérifier les formulations de la version 7 du "
                       "référentiel. La leçon P4 (s8-environnement-culture) traite l'exigence 2.5.8.")},
        ],
    },
    {
        "id": "fund-sms",
        "module": "M1-7",
        "semaine": 7,
        "titre": "Notions de base d'un système de management de la sécurité des denrées",
        "source_page": "p. 8 (définitions du Codex) ; ISO 22000:2018, §4.4 (page 22 du document indexé)",
        "objectifs": [
            "Distinguer système d'hygiène, système HACCP et plan HACCP.",
            "Comprendre la notion de vérification et le rôle du système de management.",
        ],
        "questions": [
            {"q": "Selon le Codex, un système d'hygiène alimentaire comprend :",
             "options": ["Des programmes prérequis, complétés si besoin par des mesures de maîtrise aux CCP",
                         "Seulement les contrôles du produit fini", "Uniquement un logiciel", "Un plan marketing"],
             "bonne": 0,
             "explication": "La définition (p. 8) associe les PRP et, si besoin, les mesures aux CCP.",
             "reference": "CXC 1-1969, §6 Définitions, p. 8"},
            {"q": "Selon le Codex, un système HACCP consiste en :",
             "options": ["L'élaboration d'un plan HACCP et la mise en œuvre des procédures conformes à ce plan",
                         "Un audit annuel", "Une liste d'achats", "Un contrat d'assurance"],
             "bonne": 0,
             "explication": "La définition (p. 8) relie le plan et sa mise en œuvre.",
             "reference": "CXC 1-1969, §6 Définitions, p. 8"},
            {"q": "Quelle est la fonction de la vérification, selon le Codex ?",
             "options": ["La surveillance seule suffit",
                         "Appliquer des méthodes, procédures et analyses, en plus de la surveillance, pour confirmer qu'une mesure de maîtrise fonctionne",
                         "La vérification est facultative", "Une inspection par la police"],
             "bonne": 1,
             "explication": "La définition de la vérification figure à la page 8 du Codex.",
             "reference": "CXC 1-1969, §6 Définitions, p. 8"},
        ],
        "sections": [
            {"type": "OFFICIEL", "titre": "Référence de la source",
             "texte": "CXC 1-1969 (révision 2022), définitions p. 8 ; ISO 22000:2018, clause 4.4, page 22 du document indexé.",
             "source_ref": "CXC 1-1969, §6 p. 8 ; ISO 22000 §4.4 p. 22"},
            {"type": "EXPLICATION", "titre": "Du PRP au plan HACCP",
             "texte": ("Le système d'hygiène repose sur les PRP. Le système HACCP ajoute les CCP quand un danger significatif "
                       "exige une maîtrise précise. La vérification confirme que l'ensemble fonctionne comme prévu.")},
            {"type": "RECOMMANDATION", "titre": "Un vocabulaire commun",
             "texte": ("Utiliser les définitions du Codex dans tous les documents internes, pour que chacun parle de la "
                       "même chose : danger, PRP, CCP, mesure corrective, vérification.")},
            {"type": "EXEMPLE", "titre": "Exemple pédagogique (fictif)",
             "texte": ("Une entreprise fictive de gaufrettes a des PRP solides ; son plan HACCP ne porte que sur la cuisson. "
                       "La vérification annuelle confirme la température de cuisson.")},
            {"type": "A_VERIFIER", "titre": "À relire avant usage",
             "texte": "La clause ISO 22000 4.4 est à relire dans le document indexé avant publication de cette leçon."},
        ],
    },
]

# Structure P1 (migration 9) : modules M1-1 à M1-7, une leçon par module, dans le parcours P1.
FONDAMENTAUX_MODULES = [
    ("M1-1", "Dangers biologiques, chimiques et physiques"),
    ("M1-2", "Introduction aux dangers allergènes"),
    ("M1-3", "Bonnes pratiques d'hygiène (BPH / GHP)"),
    ("M1-4", "Bonnes pratiques de fabrication (GMP)"),
    ("M1-5", "Programmes prérequis : notions"),
    ("M1-6", "Culture de sécurité des aliments : introduction"),
    ("M1-7", "Notions de base d'un système de management"),
]

# Leçons Codex et guide : pas de clauses de la base ; le champ « clauses » reste vide.
for _lesson in FONDAMENTAUX_LESSONS:
    _lesson.setdefault("clauses", [])
