# Architecture proposée (v2)

Date : 2026-12-03. Proposition uniquement : aucune table n'est créée et aucun code n'est modifié avant votre approbation.

## 1. Principes

1. **Une seule base** : `data/fssc.db` reste la source unique. Pas de deuxième base documentaire, pas de deuxième registre d'exigences.
2. **Réutilisation** : `documents`, `passages`, `clauses`, `findings`, `evidence_links`, `learning_progress`, `api_usage` et `audit_log` sont conservés et étendus. Aucune table n'est remplacée.
3. **Documents approuvés protégés** : aucune écriture automatique par l'IA. Toute modification passe par une révision en brouillon, puis une approbation humaine.
4. **Séparation des sources** : chaque information porte son origine (exigence officielle, exigence légale, explication pédagogique, document interne, proposition IA, recommandation pour l'usine).
5. **Migrations versionnées** : chaque changement de schéma est une migration numérotée (acquis en phase 0b).
6. **Pas de données inventées** : équipements, limites et valeurs ne sont saisis que par l'utilisateur ou repris d'un document vérifié, avec leur source.

## 2. Modules

```
fssc/
  core/            existant (phase 0b) : migrations, sauvegarde, restauration, audit
  inventory/       existant
  extract/         existant
  index/           existant
  standards/       nouveau : métadonnées des exigences, référentiels (ISO 22000, ISO 22002, FSSC v7)
                   reprend clauses/ et gap/ (pas de duplication)
  documents/       nouveau : cycle de vie, révisions, liens exigence–document
  factory/         nouveau : zones, lignes, équipements, dangers, mesures
  evidence/        existant
  readiness/       existant (une seule source de chiffres, voir F6)
  learning/        existant, étendu : progression, évaluations, compétences
  practice/        nouveau : cas d'atelier et grille d'évaluation
  ai/              existant, étendu : cache, routage, validation des citations, historique
app/
  pages existantes + Standards, Documents, Usine, Atelier
```

Remarque : les pages « Standards & Requirements » et « Document Management » s'ajoutent aux pages existantes. Le tableau de bord, la matrice et le suivi CAR restent en place.

## 3. Modèle de données

### 3.1 Tables existantes à réutiliser

| Table | Usage prévu |
|---|---|
| `clauses` | exigences officielles (référence unique) |
| `documents` | fichiers source (clé `rel_path`) |
| `passages` | recherche plein texte |
| `evidence_links` | preuves, avec statut et confirmations |
| `findings` | CAR, avec statut normalisé (voir 3.3) |
| `learning_progress` | progression, étendue par colonnes (voir 3.2) |
| `api_usage` | budget |
| `audit_log` | journal des actions (à alimenter sur toutes les écritures) |

### 3.2 Tables nouvelles (aucune duplication)

| Table | Rôle | Relation |
|---|---|---|
| `requirement_meta` | édition, date de publication, page, catégorie de source, applicabilité (oui / non / à vérifier) | 1–1 avec `clauses` |
| `factory_areas` | zone, étage, description, source | — |
| `production_lines` | ligne, zone, source | `factory_areas` |
| `equipment` | équipement, type (filtre, aimant, détecteur de métaux, plexiglas, verre, manomètre, cuve, cuve tampon, cuve de stockage, mélangeur, convoyeur, instrument de mesure), ligne, source | `production_lines` |
| `hazards` | danger, type (biologique, chimique, physique, allergène, fraude, défense) | — |
| `control_measures` | mesure, type (PRP, PRPo, CCP), limite (avec référence), surveillance, source | `hazards`, `equipment` |
| `documents_managed` | code, titre, catégorie, service, propriétaire, statut (brouillon, revue, approuvé, obsolète) | 1–1 avec `documents` par `rel_path` |
| `document_revisions` | version, date, auteur, approbateur, résumé du changement, chemin du fichier figé | `documents_managed` |
| `requirement_document_links` | exigence ↔ document géré | `clauses`, `documents_managed` |
| `factory_cases` | cas pratique, ligne, danger, énoncé, critères de réussite, source | `production_lines`, `hazards` |
| `learning_assessments` | réponse, score, grille utilisée, retour, date | leçon, `factory_cases` |
| `competency_records` | compétence théorique et compétence pratique, séparées, avec date | apprenant, leçon |

Remarque sur `competency_records` : l'apprenant est un seul utilisateur sur ce poste aujourd'hui. Une table `learners` n'est justifiée que si l'utilisation devient multi-utilisateur (question 2 ci-dessous).

### 3.3 Corrections proposées sur l'existant

- `findings.statut` : passer à une liste fermée (OUVERT, PARTIELLEMENT CLOS, PROBABLEMENT CLOS, CLOS CONFIRMÉ). Les textes actuels sont conservés dans `remarque`.
- `evidence_links` : rien à changer dans la structure ; la traçabilité passe par `audit_log`.
- `clauses` : ajouter les lignes ISO 22002 après validation de la source (voir phase 1).

## 4. Chaîne de traçabilité

`factory_areas` → `production_lines` → `equipment` → `hazards` → `control_measures` → `clauses` (via `requirement_document_links`) → `documents_managed` → `evidence_links`.

Règles :
- Chaque élément de la chaîne a une source (document ou saisie).
- Chaque lien est confirmé par une personne, avec la date écrite dans le document, comme aujourd'hui.
- Un lien sans source vérifiable reste « proposé ».

## 5. Modèle IA

- **Recherche** : FTS sur `passages`, `clauses` et `evidence_links`. Classement par type de source : exigence officielle, puis document approuvé, puis document en révision, puis proposition IA.
- **Validation des citations** : chaque référence citée par le modèle doit exister dans les extraits fournis. Sinon, la réponse est marquée « citation non vérifiée ».
- **Avertissement** : si aucun extrait ne soutient la réponse, l'assistant le dit au lieu de répondre.
- **Cache** : clé = hachage de la question normalisée et des identifiants d'extraits ; durée limitée ; pas de cache pour les évaluations d'apprenants.
- **Routage** : modèle léger (`claude-haiku-5-5`) par défaut ; modèle plus puissant seulement sur demande explicite, avec estimation affichée avant l'appel.
- **Budget** : plafond de 10 $ par mois maintenu. Toute augmentation exige votre accord. Le journal `api_usage` reste sans contenu de question.
- **Pas d'envoi massif** : seulement les extraits pertinents, jamais un dossier complet.
- **Évaluation d'apprenant** : grille fixe ; l'IA applique la grille et cite les références, elle ne note pas librement.

## 6. Sauvegarde et récupération

- Acquis en phase 0b : sauvegarde quotidienne, sauvegarde avant migration, 10 copies conservées, restauration explicite.
- À ajouter : copie hors du disque de la base (question 4 ci-dessous).
- Les fichiers de `data/converted/` ne sont pas sauvegardés (données dérivées, régénérables), et les contrats en sont exclus.

## 7. Sécurité

- Contrats : décision à prendre sur les 5 documents indexés (question 3 ci-dessous).
- Clé API : toujours dans la variable d'environnement, jamais dans les fichiers ni dans les journaux.
- Journal d'audit : alimenter `audit_log` pour toutes les écritures (confirmations, rejets, modifications de documents, saisies d'usine).
- Données d'usine : aucune donnée de l'usine n'est envoyée à l'IA sans extrait précis et sans accord.

## 8. Ce qui n'est pas proposé

- Pas de deuxième base ni de DMS externe.
- Pas de modèle de langage local.
- Pas d'authentification multi-utilisateur tant que l'utilisation reste individuelle.
- Pas de réécriture de `documents` : les nouvelles tables pointent vers `rel_path`.
