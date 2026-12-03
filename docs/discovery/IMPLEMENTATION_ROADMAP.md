# Feuille de route d'implémentation

Date : 2026-12-03. Chaque phase démarre seulement après ton approbation explicite. Chaque phase se termine par les tests, la vérification dans le navigateur et la mise à jour de `PROJECT_STATUS.md`.

## Ordre proposé

| Phase | Objet | Dépend de | Complexité | Risque principal |
|---|---|---|---|---|
| 0 | Discovery (ce document) | — | Faible | Aucun |
| 0b | Fondations : dépôt git, sauvegarde, migrations versionnées, journal d'audit | 0 | Moyenne | Changement de schéma sur une base de 81 Mo |
| 1 | Standards : métadonnées des exigences (édition, source, page, catégorie) et vérification d'ISO 22002 | 0b | Moyenne | Sources ISO 22002 FR illisibles (F13) |
| 2 | Documents : cycle de vie, révisions, liens exigence–document | 0b, 1 | Élevée | Dupliquer `documents` existant |
| 3 | Usine : zones, lignes, équipements, dangers, mesures | 0b | Élevée | Inventer des équipements ou des limites |
| 4 | Mode atelier : cas réels, évaluation, exercices ciblés | 3, 1 | Élevée | Évaluations IA non vérifiées |
| 5 | Formation : compétences séparées, historique des évaluations, progression | 4 | Moyenne | Mélanger connaissance et compétence |
| 6 | IA : cache, routage, validation des citations, historique | 1, 2 | Moyenne | Dépassement du budget |
| 7 | Tableau de bord intégré et page Audit readiness | 2, 3, 6 | Moyenne | Divergence des chiffres (F6) |
| 8 | Sauvegarde, sécurité, performance, déploiement | toutes | Moyenne | Données sensibles (F8) |

## Phase 0b : fondations (recommandée en premier)

1. Initialiser un dépôt git local (sans publication).
2. Ajouter `fssc/core/migrations.py` : scripts numérotés, `user_version` mis à jour.
3. Ajouter la sauvegarde : copie datée de `fssc.db` avant chaque migration (10 copies conservées).
4. Ajouter le journal d'audit des confirmations (qui, quand).
5. Tests : migration sur copie de la base réelle, restauration, idempotence.

Critère d'acceptation : la base réelle migre sans perte, les 83 tests passent, une sauvegarde restaurée donne les mêmes chiffres.

## Phase 1 : standards

- Ajouter `requirement_meta` (édition, source, page, catégorie).
- Vérifier les éditions d'ISO 22000 et de FSSC v7 contre les PDF présents.
- ISO 22002 : établir si une version lisible est disponible ; sinon marquer « à vérifier manuellement ».
- Critère : chaque exigence a une catégorie et une source ; aucune exigence sans référence.

## Phase 2 : documents

- Ajouter `documents_managed`, `document_revisions`, `requirement_document_links`.
- Ne pas recréer `documents` : les nouvelles tables pointent vers `rel_path`.
- Règle : un document approuvé ne peut pas être modifié par l'IA ; toute proposition crée une révision en brouillon.
- Critère : un document approuvé a une révision figée ; une proposition IA apparaît en brouillon, sans toucher au fichier.

## Phase 3 : usine

- Ajouter `factory_areas`, `production_lines`, `equipment`, `hazards`, `control_measures`.
- Saisie par l'utilisateur uniquement ; aucun équipement inventé. Les équipements cités dans les documents sont proposés, pas créés.
- Critère : chaque équipement a une source (document ou saisie) ; chaque limite a une référence.

## Phase 4 : mode atelier

- Première leçon : PRPo sur la filtration (exemple du cahier des charges), avec les 2 mm et 5 mm uniquement si les documents d'usine les confirment.
- Évaluation : grille fixe (éléments corrects, manquants, hypothèses incorrectes, risque, améliorations). L'IA applique la grille, elle ne note pas librement.
- Critère : chaque réponse évaluée cite ses références ; aucune recommandation IA n'est présentée comme une exigence.

## Phase 5 : formation

- Séparer connaissance (quiz) et compétence (cas pratique).
- Historique complet des évaluations.
- Une leçon n'est « terminée » qu'après évaluation réussie, pas à l'ouverture.

## Phase 6 : IA

- Cache avec clé de hachage ; routage ; validation des citations ; historique.
- Critère : une réponse sans citation valide est signalée ; le budget bloque l'appel au-delà de 10 $.

## Phase 7 : tableau de bord et audit readiness

- Une seule source de chiffres (fonctions communes).
- Page « Audit readiness » dans l'interface, qui appelle le module `readiness`.

## Phase 8 : sauvegarde, sécurité, déploiement

- Politique de sauvegarde validée ; exclusion des contrats des partages.
- Test de restauration complet.
- Vérification de la performance sur 8 Go de RAM.

## Points à décider avant la phase 0b

1. Faut-il un dépôt git local ? (recommandé)
2. La sauvegarde automatique est-elle acceptable à chaque lancement, ou seulement sur demande ?
3. Les contrats dans `data/converted/` : supprimer, ou seulement les exclure des sauvegardes ?
4. Ordre : commencer par la gestion documentaire (phase 2) ou par l'usine (phase 3) ?
5. Le plafond de 10 $ par mois est-il maintenu ?

## Ce qui ne change pas

- Le dossier source reste en lecture seule.
- Aucune CAR n'est close automatiquement.
- Aucun document approuvé n'est modifié automatiquement.
- Aucune exigence n'est inventée.
