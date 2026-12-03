# Audit technique du projet FSSC Assistant (v2)

Date : 2026-12-03. Remplace la version du même jour, rédigée avant la phase 0b.
Phase : découverte uniquement. Aucun code métier modifié, aucune migration, aucune installation. Seules des lectures ont été faites (base en lecture seule, exécution de la suite de tests).

## 1. Périmètre inspecté

- Structure : `fssc/` (core, inventory, extract, index, clauses, gap, evidence, ai, readiness, learning), `app/` (main.py, views.py), `tests/` (24 fichiers), `docs/`, `reports/`, `data/`, `referentiels/`.
- Documentation : `PROJECT_STATUS.md`, `docs/specs/2026-12-03-fssc-assistant-design.md`, plans dans `docs/superpowers/plans/`, documents `docs/operations/`.
- Base `data/fssc.db` : lue en lecture seule (`mode=ro`), schéma et comptages.
- Tests : exécutés, 109 réussis.
- Dépôt Git : présent, branche `main`, deux commits (`2b5c437`, `5995794`), sans remote.

## 2. État vérifié de la base

| Élément | Valeur vérifiée |
|---|---|
| Intégrité (`integrity_check`) | ok |
| Version de schéma (`user_version`) | 1 (`schema_migrations` : 1 ligne, statut ok) |
| `documents` | 1 716 |
| `passages` (FTS5) | 18 140 |
| `clauses` | 63 : ISO 22000:2018 = 42 ; FSSC v7 §2.5 = 21. **Aucune entrée ISO 22002.** |
| `evidence_links` | 78 : confirme 24, propose 10, rejete 44 |
| `findings` (CAR) | 9, champ `statut` en texte libre (plusieurs formulations) |
| `learning_progress` | 1 ligne (meilleur score seulement) |
| `api_usage` | 3 lignes |
| `audit_log` | 0 ligne (créée en phase 0b, aucune action enregistrée depuis) |
| Tables factory / documents gérés / cas pratiques | **absentes** |

Remarque : `PROJECT_STATUS.md` parle de 22 exigences avec preuve confirmée ; la base compte 24 liens confirmés, dont certaines exigences ont plusieurs liens. Le chiffre de 22 exigences distinctes est celui du rapport de préparation : les deux nombres sont à réconcilier avant le prochain rapport.

## 3. Constats

### 3.1 Points solides (vérifiés)

- **Lecture seule de la source** : l'inventaire et l'extraction n'écrivent que dans `data/`, `reports/`, `logs/`.
- **Clé API** : lue uniquement depuis `ANTHROPIC_API_KEY` (`fssc/ai/client.py`). Aucune clé dans le dépôt.
- **Plafond budgétaire** : 10 $ par mois, appliqué avant chaque appel (`fssc/ai/budget.py`), journal `api_usage`.
- **Règle de preuve** : un lien proposé n'est pas une preuve ; une CAR n'est close que si son statut est `CLOS CONFIRMÉ`. **À vérifier** : la règle compare un texte libre ; une formulation différente ne serait pas reconnue comme close, ce qui reste sûr mais fragile.
- **Sauvegarde et restauration** (phase 0b) : sauvegarde quotidienne, sauvegarde avant migration, restauration explicite avec confirmation, copie de sécurité. Testées sur une copie.
- **Migrations versionnées** (phase 0b) : `user_version`, transactions, reprise détectée.
- **Dépôt Git local** (phase 0b) : `.gitignore` qui exclut données, sauvegardes, rapports, journaux, référentiels et contrats.

### 3.2 Faiblesses

| # | Constat | Risque | Gravité |
|---|---|---|---|
| F1 | Référentiel ISO 22002 absent de `clauses` (ni 22002-1, ni 22002-100) | Les PRP ne sont pas couverts par la matrice ; l'audit porte sur ISO/TS 22002-1:2025 | **Élevée** |
| F2 | Couverture FSSC v7 limitée à la section 2.5 (21 entrées) ; §2.1 à 2.4 et parties 3+ non structurées | Couverture incomplète du référentiel d'audit | **Élevée** |
| F3 | Extraction ISO/TS 22002-1 FR de mauvaise qualité (mots collés, 14 pages) | Recherche et exigences peu fiables pour cette norme | **Élevée** |
| F4 | Contrats indexés : 5 documents contractuels ont des passages dans `passages` ; ils sont donc dans chaque sauvegarde de `fssc.db` | Exposition de données sensibles si la base est partagée | **Élevée** |
| F5 | `data/converted/` contient les copies des contrats (non versionnées, non sauvegardées) | Limité, mais à traiter avec F4 | Moyenne |
| F6 | Calcul des lacunes à deux endroits (`evidence/registry.gaps` et `readiness/build.py`) | Divergence de chiffres | Moyenne |
| F7 | Statut des CAR en texte libre | Règle de clôture fragile | Moyenne |
| F8 | Aucune gestion des utilisateurs : toute personne sur le poste peut confirmer une preuve (l'opérateur est une variable d'environnement, pas une identité) | Traçabilité limitée | Moyenne |
| F9 | Contenu de formation en Python (`learning/content.py`), 12 leçons, aucun cas d'atelier | Modification impossible depuis l'interface ; pas de pratique | Moyenne |
| F10 | `learning_progress` ne garde que le meilleur score ; pas de position, pas d'historique | Pas de suivi de progression réel | Moyenne |
| F11 | Assistant IA : un seul modèle (`claude-haiku-5-5`), pas de cache, pas de validation des citations, pas d'historique | Coût et fiabilité des réponses | Moyenne |
| F12 | Pas de modèle usine ni de cycle de vie des documents | Fonctions du cahier des charges absentes | Élevée (pour le périmètre demandé) |
| F13 | Chemin source codé en dur dans `app/views.py` | Portabilité | Faible |
| F14 | Rapports CSV/Markdown régénérés à la main, pouvant être périmés | Confusion de version | Moyenne |
| F15 | `evidence_links` : colonne `second_confirme_le` ajoutée par migration, donc historique des confirmations limité au dernier état | Traçabilité incomplète (le journal `audit_log` la complète, sans être encore alimenté par tous les chemins) | Faible |

### 3.3 Duplications

- Règles de lacunes (F6).
- Listes de termes de recherche (`gap/hints.py`) et exclusions (`evidence/propose.py`, `gap/analysis.py`) partiellement dupliquées.
- CAR dans `findings` (base) et `reports/car_suivi_2024_2025.csv` (copie).

## 4. Sécurité et intégrité

1. Clé API : non exposée dans le projet. Une clé collée dans une conversation antérieure doit être considérée comme compromise et révoquée (signalé le 2026-12-03).
2. Données sensibles : F4 et F5.
3. Traçabilité des confirmations : F8, F15.
4. Sauvegarde : en place, mais sur le même disque que la base (une copie externe reste nécessaire).
5. Intégrité : `integrity_check` ok, migrations transactionnelles.

## 5. Vérification des affirmations de `PROJECT_STATUS.md`

| Affirmation | Résultat |
|---|---|
| 12 leçons, 36 questions | Vérifié dans `content.py` |
| 109 tests OK | Vérifié à l'exécution |
| 22 exigences avec preuve confirmée | Cohérent avec le rapport ; 24 liens confirmés au total (à réconcilier) |
| Assistant IA opérationnel | **Partiellement** : l'appel a fonctionné une fois ; pas de cache, pas d'historique, citations non validées |
| Formation « 12 semaines » | Vrai pour le nombre de leçons ; pas de progression par semaine ni d'évaluation de compétence |
| Lecture seule de la source | Vérifié pour l'inventaire et l'extraction |
| Équipements de l'usine (FOX01, FOX02, HOLLOW, HEBENSTREIT 01/02, filtres, aimants, etc.) | **Non vérifié** : aucun modèle usine dans le code ; mention possible dans des documents source, à retrouver avant toute saisie |

## 6. Conclusion

Le socle est sain : base intègre, migrations, sauvegardes, Git, tests, budget IA, règles de preuve. Trois chantiers bloquent la suite du cahier des charges : (1) couverture réelle des référentiels (ISO 22002 absent, FSSC v7 partiel), (2) absence de modèle usine et de gestion documentaire, (3) contenu pédagogique non structuré. La sécurité des contrats (F4) doit être tranchée avant tout partage.
