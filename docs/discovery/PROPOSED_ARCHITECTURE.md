# Architecture proposée

Date : 2026-12-03. Proposition uniquement, aucune implémentation.

## 1. Principes

1. **Une seule base** : `data/fssc.db` reste la source unique. Pas de deuxième base de documents ni de deuxième registre d'exigences.
2. **Réutilisation** : `documents`, `passages`, `clauses`, `findings`, `evidence_links`, `learning_progress` et `api_usage` sont conservés et étendus, pas remplacés.
3. **Documents approuvés protégés** : aucune écriture automatique ; toute modification passe par une révision et une approbation humaine.
4. **Séparation des sources** : chaque information porte son origine (officielle, pédagogique, IA, recommandation usine).
5. **Migrations versionnées** : chaque changement de schéma est un script numéroté, appliqué une seule fois et enregistré dans `user_version` ou une table `schema_migrations`.

## 2. Modules

```
fssc/
  core/            (nouveau) connexion, migrations, sauvegarde, journal d'audit
  inventory/       (existant)
  extract/         (existant)
  index/           (existant)
  standards/       (nouveau, à partir de clauses/ et gap/)
  documents/       (nouveau) cycle de vie, révisions, liens exigence–document
  factory/         (nouveau) zones, lignes, équipements, dangers, mesures
  evidence/        (existant)
  readiness/       (existant)
  learning/        (existant, étendu : évaluations, compétences)
  practice/        (nouveau) cas d'atelier et évaluation des réponses
  ai/              (existant, étendu : cache, routage, validation des citations)
app/
  pages existantes + Standards, Documents, Usine, Atelier
```

## 3. Modèle de données proposé

Tables **nouvelles** (aucune duplication des tables existantes) :

| Table | Rôle | Relation |
|---|---|---|
| `schema_migrations` | historique des migrations | — |
| `requirement_meta` | édition, source, page, applicabilité, catégorie (officiel / pédagogique / IA / usine) | 1–1 avec `clauses` |
| `factory_areas` | zone, étage, description | — |
| `production_lines` | ligne, zone | `factory_areas` |
| `equipment` | équipement, type (filtre, aimant, détecteur, manomètre, cuve, mélangeur, convoyeur, instrument), ligne | `production_lines` |
| `hazards` | danger, type (biologique, chimique, physique, allergène, fraude, défense) | — |
| `control_measures` | mesure, type (PRP, PRPo, CCP), limite, surveillance | `hazards`, `equipment` |
| `documents_managed` | code, titre, catégorie, service, propriétaire, statut (brouillon, revue, approuvé, obsolète) | lié à `documents` existant par `rel_path` |
| `document_revisions` | version, date, auteur, approbateur, résumé du changement, chemin du fichier historique | `documents_managed` |
| `requirement_document_links` | exigence ↔ document géré | `clauses`, `documents_managed` |
| `factory_cases` | cas pratique, ligne, danger, énoncé, critères | `production_lines`, `hazards` |
| `learning_assessments` | réponse, score, détails, date | `factory_cases` ou leçon |
| `competency_records` | compétence théorique et pratique séparées | utilisateur, leçon |

Aucune table n'est créée tant que les décisions de la section 8 ne sont pas prises.

## 4. Chaîne de traçabilité

`factory_areas` → `production_lines` → `equipment` → `hazards` → `control_measures` → `clauses` (via `requirement_document_links`) → `documents_managed` → `evidence_links`.

Chaque lien est confirmé par une personne, avec une date écrite, comme aujourd'hui.

## 5. Modèle IA

- **Retrieval** : FTS sur `passages` (documents), `clauses` (exigences) et `evidence_links` (preuves). Résultats classés par source : exigence officielle d'abord, puis document approuvé, puis document en révision, puis IA.
- **Validation des citations** : chaque numéro cité par l'IA doit correspondre à un extrait fourni ; sinon la réponse est signalée.
- **Cache** : clé = hash de la question normalisée + hash des extraits ; durée limitée ; pas de cache pour les évaluations d'apprenants.
- **Routage** : modèle léger (Haiku 5.5) pour les questions simples et les QCM ; modèle plus puissant seulement sur demande explicite, avec plafond.
- **Budget** : plafond de 10 $ conservé. Toute augmentation exige ton accord.
- **Pas d'envoi massif** : jamais de dossier complet, seulement les extraits pertinents.

## 6. Sauvegarde et récupération

- Copie de `data/fssc.db` avant chaque migration, puis une fois par jour (déclenchée par l'utilisateur ou au lancement).
- Rotation : 10 copies conservées dans `backups/`.
- Restauration : commande dédiée, qui crée d'abord une copie de l'état courant.
- Les fichiers de `data/converted/` ne sont pas sauvegardés par défaut (données dérivées, régénérables).

## 7. Sécurité

- Dossier `data/converted/` : retirer les contrats et documents contractuels, ou les marquer comme confidentiels et les exclure des sauvegardes partagées.
- Journal d'audit des confirmations : qui, quand, quelle preuve (table existante `evidence_links.confirme_le` à compléter avec un champ d'auteur).
- Clé API : toujours dans la variable d'environnement, jamais dans les fichiers.

## 8. Choix d'architecture à valider

1. Faut-il un champ « utilisateur » sur chaque confirmation, même sans système d'accès ?
2. Les documents approuvés restent-ils dans `referentiels/` et `data/converted/`, ou dans un dossier séparé avec copies versionnées ?
3. Le mode atelier est-il à usage individuel (sur le poste) ou partagé (plusieurs personnes) ?
