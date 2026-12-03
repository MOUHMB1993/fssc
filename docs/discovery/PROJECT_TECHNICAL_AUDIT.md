# Audit technique du projet FSSC Assistant

Date : 2026-12-03. Phase : découverte uniquement. Aucun code, aucune base de données et aucune installation n'ont été modifiés.

## 1. Périmètre inspecté

- Structure du projet : `fssc/` (inventory, extract, index, clauses, gap, evidence, ai, readiness, learning), `app/` (main, views), `tests/`, `docs/`, `reports/`, `data/`, `referentiels/`.
- Documentation : `PROJECT_STATUS.md`, `docs/specs/2026-12-03-fssc-assistant-design.md`, deux plans dans `docs/superpowers/plans/`.
- Base : `data/fssc.db`, lue en lecture seule (contrôle d'intégrité et comptage des lignes).
- Dépôt de version : absent (`git` non initialisé).

## 2. État vérifié de la base

| Élément | Valeur vérifiée |
|---|---|
| Taille du fichier | 81 Mo |
| Intégrité (`PRAGMA integrity_check`) | ok |
| Version de schéma (`user_version`) | 0 : aucun système de migration versionné |
| Documents indexés (`documents`) | 1 716 |
| Passages (`passages`, FTS5) | 18 140 |
| Exigences (`clauses`) | 63 (dont 9 titres de chapitre) |
| Liens de preuve (`evidence_links`) | 78 |
| CAR (`findings`) | 9 |
| Progression de formation (`learning_progress`) | 1 ligne |
| Usage de l'API (`api_usage`) | 3 lignes |

## 3. Constats techniques

### 3.1 Points solides

- **Lecture seule du dossier source** : le code d'inventaire et d'extraction n'écrit que dans `data/`, `reports/` et `logs/`.
- **Clé API** : lue uniquement depuis `ANTHROPIC_API_KEY` (`fssc/ai/client.py`). Aucun fichier du projet ne contient de clé (recherche effectuée, aucun résultat).
- **Garde-fou budgétaire** : plafond de 10 $ par mois, appliqué avant tout appel (`fssc/ai/budget.py`), avec journal dans `api_usage`.
- **Règle de preuve** : un lien proposé n'est pas une preuve. Une CAR n'est close que si son statut est `CLOS CONFIRMÉ`.
- **Intégrité de la base** : vérifiée, sans erreur.
- **Tests** : 83 tests unitaires, tous réussis.

### 3.2 Faiblesses

| # | Constat | Risque | Gravité |
|---|---|---|---|
| F1 | Aucun dépôt de version (pas de `git`) | Perte ou régression non détectée | Élevée |
| F2 | Aucune sauvegarde automatique ni procédure de restauration de `fssc.db` (81 Mo) | Perte totale des confirmations humaines | Élevée |
| F3 | Pas de système de migrations (`user_version` = 0). Les colonnes sont ajoutées à la volée (`ALTER TABLE` dans `registry.init_schema`) | Schéma difficile à reproduire et à faire évoluer | Moyenne |
| F4 | Le schéma de `clauses` est créé dans `fssc/clauses/build.py`, mais d'autres modules le supposent déjà présent | Ordre d'initialisation fragile | Moyenne |
| F5 | Le contenu pédagogique de la formation est écrit en Python (`fssc/learning/content.py`) et non en base | Modification impossible depuis l'interface | Faible |
| F6 | Le calcul des lacunes existe à deux endroits (`registry.gaps` et `readiness/build.py`) | Risque de divergence des chiffres (déjà corrigé une fois) | Moyenne |
| F7 | Les rapports CSV et Markdown dans `reports/` sont régénérés à la main ; ils peuvent contenir des valeurs périmées | Confusion sur la version à utiliser | Moyenne |
| F8 | Le dossier `data/converted/` contient des copies de documents contractuels (contrat de licence, cahier des charges) | Exposition de données sensibles si le dossier est partagé | Élevée |
| F9 | Chemin source codé en dur dans `app/views.py` (`SOURCE_ROOT`) | Portabilité limitée | Faible |
| F10 | Aucune gestion des utilisateurs ni des droits : toute personne ayant accès au poste peut confirmer une preuve | Traçabilité limitée à « une personne sur ce poste » | Moyenne |
| F11 | Pas d'index sur `evidence_links(referentiel, numero)` ni sur `findings(clause)` | Lenteur possible à grande échelle (faible aujourd'hui) | Faible |
| F12 | `readiness/__main__.py` utilise `with sqlite3.connect(...)` sans fermeture explicite | Connexion laissée ouverte (sans effet visible aujourd'hui) | Faible |
| F13 | La qualité des extractions ISO/TS 22002-1 FR est mauvaise (mots collés, 14 pages) | Recherche et extraction peu fiables pour cette norme | Élevée |

### 3.3 Duplications

- Les règles de lacunes (F6).
- Les listes d'indices de recherche (`gap/hints.py`) et les exclusions (`propose.py` et `analysis.py`) sont partiellement dupliquées.
- Les CAR existent à la fois dans `findings` (base) et dans `reports/car_suivi_2024_2025.csv` (copie).

## 4. Risques de sécurité et d'intégrité

1. **Clé API** : sécurisée pour l'instant. Le risque reste humain : une clé déjà collée dans une conversation doit être révoquée (signalé le 2026-12-03).
2. **Données sensibles** : copies de contrats dans `data/converted/` (F8).
3. **Pas de sauvegarde** (F2).
4. **Pas de piste d'audit des utilisateurs** (F10).
5. **Journal `api_usage`** : enregistre le coût estimé et réel, mais pas la question ni le résultat (ce qui est voulu, pour ne pas stocker de données sensibles).

## 5. Vérifications des affirmations de `PROJECT_STATUS.md`

- « 12 leçons et 36 questions » : vérifié dans le code (`content.py`).
- « 83 tests OK » : vérifié à l'exécution.
- « 22 exigences avec preuve confirmée » : vérifié dans le tableau de bord.
- « Assistant IA opérationnel » : partiellement. L'appel fonctionne (test du 2026-12-03), mais l'interface ne garde pas l'historique des questions, et aucune réponse n'est mise en cache.
- « Lecture seule de la source » : vérifié pour l'inventaire et l'extraction. La copie d'archives SGS a été faite dans `data/converted/` (dossier de travail, non source).

## 6. Conclusion

Le projet est fonctionnel et sûr pour un usage d'une personne. Il n'est pas encore prêt pour un usage partagé ou une industrialisation, car il manque la sauvegarde, la gestion des versions, un système de migrations et une gestion des droits.
