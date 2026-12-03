# Feuille de route d'implémentation (v2)

Date : 2026-12-03.

**Décision de l'utilisateur (2026-12-03) : les phases 3 (usine) et 4 (mode atelier) sont retirées du périmètre.** Les sections « Phase 3 » et « Phase 4 » ci-dessous, ainsi que les questions 6 et les mentions d'équipements dans les autres documents, ne s'appliquent plus. Aucun modèle d'usine ni cas d'atelier ne sera créé sans nouvelle demande.

Chaque phase démarre seulement après votre approbation explicite. Chaque phase se termine par les tests, la vérification dans le navigateur et la mise à jour de `PROJECT_STATUS.md`.

## 1. Ordre proposé

| Phase | Objet | Dépend de | Complexité | Risque principal | État |
|---|---|---|---|---|---|
| 0 | Découverte (ce document) | — | Faible | Aucun | En cours d'approbation |
| 0b | Fondations : Git, sauvegarde, migrations, audit | 0 | Moyenne | Changement de schéma | **Terminée** |
| 1 | Standards : métadonnées, validation d'ISO 22002, couverture FSSC v7 | 0 | Élevée | Sources ISO 22002 FR illisibles (F3) ; sources à vérifier | À approuver |
| 2 | Documents : cycle de vie, révisions, liens exigence–document | 0b, 1 | Élevée | Dupliquer `documents` | À approuver |
| 3 | ~~Usine : zones, lignes, équipements, dangers, mesures~~ | — | — | — | **Retirée du périmètre (décision de l'utilisateur)** |
| 4 | ~~Mode atelier : cas réels, évaluation, exercices~~ | — | — | — | **Retirée du périmètre (décision de l'utilisateur)** |
| 5 | Formation : progression, historique, compétence séparée (sans cas d'usine) | 1 | Moyenne | Confondre connaissance et compétence | À approuver |
| 6 | IA : cache, routage, validation des citations, historique | 1, 2 | Moyenne | Dépassement du budget | À approuver |
| 7 | Tableau de bord intégré et page Audit readiness | 2, 6 | Moyenne | Divergence des chiffres (F6) | À approuver |
| 8 | Sauvegarde, sécurité, performance, déploiement | toutes | Moyenne | Données sensibles (F4, F5) | À approuver |

Remarque sur l'ordre : la phase 1 est placée avant la phase 2, car les documents doivent être reliés à des exigences vérifiées. La phase 4 est la priorité pédagogique demandée, mais elle dépend de la phase 1 (exigences) et de la phase 3 (données de l'usine) pour être fiable.

## 2. Détail des phases

### Phase 1 : Standards

Tâches :
- Ajouter `requirement_meta` (édition, date, page, catégorie de source, applicabilité).
- Vérifier les éditions d'ISO 22000:2018 et de FSSC v7 contre les PDF présents.
- ISO/TS 22002-1:2025 et ISO/TS 22002-100:2025 : établir si une version FR lisible existe ; sinon, les versions EN ou AR lisibles sont utilisées comme référence, avec la mention « traduction à vérifier ».
- Compléter FSSC v7 au-delà de §2.5, par sections, après revue manuelle du PDF.

Critère d'acceptation : chaque exigence a une catégorie, une source et une page (ou la mention « non vérifiée ») ; aucune exigence sans référence.

Vérifications nécessaires avant de commencer : quelles éditions sont réellement applicables à l'usine pour l'audit (question 1).

### Phase 2 : Documents

Tâches :
- Ajouter `documents_managed`, `document_revisions`, `requirement_document_links`.
- Ne pas recréer `documents` : les nouvelles tables pointent vers `rel_path`.
- Ajouter une règle écrite : un document approuvé n'est jamais modifié ; toute proposition crée une révision en brouillon.

Critère d'acceptation : un document approuvé a une révision figée ; une proposition IA apparaît en brouillon sans toucher au fichier ; chaque changement est dans `audit_log`.

### Phase 3 : Usine

Tâches :
- Ajouter `factory_areas`, `production_lines`, `equipment`, `hazards`, `control_measures`.
- Saisie par l'utilisateur uniquement. Les équipements cités dans les documents sont proposés avec leur source, jamais créés automatiquement.
- Vérifier d'abord les noms et les zones (FOX01, FOX02, HOLLOW, HEBENSTREIT 01 et 02, tartinage, rework, broyage du sucre, traitement d'eau, magasins) dans les documents source.

Critère d'acceptation : chaque équipement a une source ; chaque limite a une référence ; aucun équipement ni limite n'est présent sans source.

### Phase 4 : Mode atelier

Tâches :
- Premier cas : PRPo sur la filtration. Les valeurs (2 mm après le tartinage, 5 mm après le mélangeur, 2 mm après la cuve) sont **à vérifier** dans les enregistrements d'usine avant usage ; sans vérification, le cas est présenté avec des valeurs à compléter.
- Étapes : comprendre, exemple d'usine, cas réel, évaluation, documentation, compétence.
- Évaluation : grille fixe (éléments corrects, manquants, hypothèses incorrectes, analyse du risque, améliorations, références). L'IA applique la grille, elle ne note pas librement.
- Exercices ciblés générés à partir des points faibles.

Critère d'acceptation : chaque réponse évaluée cite ses références ; aucune recommandation IA n'est présentée comme une exigence ; un cas sans donnée vérifiée est signalé.

### Phase 5 : Formation

Tâches :
- Séparer connaissance (quiz) et compétence pratique (cas).
- Historique complet des évaluations (`learning_assessments`).
- Une leçon n'est « terminée » qu'après évaluation réussie, jamais à l'ouverture.
- Dernière position, leçons ouvertes, date de fin.
- Recommandations à partir des résultats.

Critère d'acceptation : une leçon ouverte n'est pas marquée terminée ; les deux compétences sont affichées séparément.

### Phase 6 : IA

Tâches :
- Cache avec clé de hachage ; routage léger/puissant ; validation des citations ; historique des questions.
- Budget : plafond de 10 $ conservé ; estimation affichée avant chaque appel.

Critère d'acceptation : une réponse sans citation valide est signalée ; le budget bloque l'appel au-delà de 10 $ ; aucune clé dans les journaux.

### Phase 7 : Tableau de bord et Audit readiness

Tâches :
- Une seule source de chiffres (fonctions communes pour lacunes et tableau de bord, voir F6).
- Page « Audit readiness » dans l'interface, appelant le module `readiness`.
- Libellés du tableau de bord corrigés.

Critère d'acceptation : les mêmes chiffres partout ; le rapport et la page donnent le même résultat.

### Phase 8 : Sauvegarde, sécurité, performance, déploiement

Tâches :
- Copie de sauvegarde hors du disque de la base (si vous en disposez).
- Politique de contrats : exclusion confirmée des partages (F4, F5).
- Test de restauration complet ; mesure de mémoire et de temps sur le poste (i3, 7,9 Go).

Critère d'acceptation : restauration testée et documentée ; mesure de performance consignée.

## 3. Estimations et risques

- Complexité : élevée pour les phases 1, 2, 3, 4 ; moyenne pour les autres.
- Risque transversal : la qualité des sources (ISO 22002 FR, FSSC v7 partiel) conditionne la fiabilité de tout le reste.
- Risque de données : les équipements et limites de l'usine ne doivent venir que de l'usine.
- Risque de budget : les phases 4 et 6 augmentent les appels API ; le plafond de 10 $ doit être vérifié à chaque phase.

## 4. Ce qui ne change pas

- Le dossier source reste en lecture seule.
- Aucune CAR n'est close automatiquement.
- Aucun document approuvé n'est modifié automatiquement.
- Aucune exigence n'est inventée.
- Aucune donnée d'usine n'est inventée.

## 5. Questions de décision

1. **Éditions applicables** : confirmez-vous ISO 22000:2018, ISO/TS 22002-1:2025, ISO/TS 22002-100:2025 et FSSC v7 (version 7.0, mai 2026) comme référentiels de l'audit ? Des éditions antérieures sont-elles encore pertinentes pour une partie de l'audit ?
2. **Utilisateurs** : l'usage reste-t-il individuel sur ce poste, ou plusieurs personnes (qualité, production, maintenance) devront-elles confirmer des preuves ? Cela change la gestion des droits.
3. **Contrats indexés** : les 5 documents contractuels restent-ils dans l'index, sont-ils retirés (accord explicite requis), ou faut-il les exclure des sauvegardes complètes ?
4. **Sauvegarde externe** : disposez-vous d'un support externe (disque, cloud local) pour une copie hors du disque de la base ?
5. **Ordre** : commencer par les standards (phase 1), ou par les documents (phase 2) ? Ma recommandation : phase 1 d'abord.
6. **Données de l'usine** : pouvez-vous fournir ou confirmer la liste des équipements et des zones (FOX01, FOX02, HOLLOW, HEBENSTREIT 01 et 02, etc.) et les valeurs de filtration (2 mm, 5 mm) avec leurs enregistrements ? Sans cela, la phase 3 et le premier cas de la phase 4 restent bloqués.
7. **ISO/TS 22002-1 FR** : acceptez-vous d'utiliser les versions EN ou AR lisibles comme référence, avec la mention « traduction à vérifier », tant qu'une version FR exploitable n'est pas trouvée ?
8. **Budget IA** : le plafond de 10 $ par mois est-il maintenu pour toutes les phases ?
9. **Arabe** : quels textes doivent être traduits en arabe (explications seulement, ou interface) ?
