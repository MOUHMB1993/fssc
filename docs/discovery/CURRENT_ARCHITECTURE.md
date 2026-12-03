# Architecture actuelle (v2)

Date : 2026-12-03. Décrit l'état réel du code après la phase 0b, tel qu'inspecté.

## 1. Vue d'ensemble

```
Dossier source (lecture seule)  D:\8-FSSC 22000 UOM 2026
        │
        ▼
fssc/inventory  ──► reports/inventory*.csv, summary.json
        │
        ▼
fssc/extract  (PDF, DOCX, XLSX, PPTX, VSDX)
        │
        ▼
fssc/index  ──► data/fssc.db : documents, passages (FTS5)
        │
        ├──► fssc/clauses  ──► clauses (63 entrées : ISO 22000 et FSSC v7 §2.5)
        ├──► fssc/gap      ──► indices de recherche (hints.py, analysis.py)
        ├──► fssc/evidence ──► findings, evidence_links (propose, confirm, second_confirm, reject)
        ├──► fssc/readiness ──► reports/checklist_*.csv, rapport_preparation_*.md
        ├──► fssc/learning ──► learning_progress (contenu dans content.py)
        ├──► fssc/ai       ──► api_usage (budget, client Claude, retrieval)
        └──► fssc/core     ──► schema_migrations, audit_log, backups/, logs/
                │
                ▼
        app/main.py + app/views.py  (Streamlit, 8 pages)
```

## 2. Modules et responsabilités

| Module | Fichiers | Rôle | Dépendances |
|---|---|---|---|
| `fssc/core` | migrations.py, backup.py, restore.py, startup.py, audit.py, confidentiality.py, __main__.py | Migrations, sauvegardes, restauration, journal d'audit, détection des contrats | sqlite3 |
| `fssc/inventory` | scanner.py, handling.py, reports.py, pdf_probe.py | Inventaire en lecture seule, sonde PDF | pymupdf |
| `fssc/extract` | extractors.py | Texte et tables par type de fichier | pymupdf, python-docx, openpyxl, python-pptx, zipfile |
| `fssc/index` | store.py, __main__.py | Tables `documents` et `passages` (FTS5), recherche | sqlite3 |
| `fssc/clauses` | parser.py, build.py | Construction de `clauses` | — |
| `fssc/gap` | hints.py, analysis.py | Mots-clés et candidats de preuve | index |
| `fssc/evidence` | registry.py, propose.py, __main__.py | Liens, confirmations, rejets, CAR, lacunes | index, clauses |
| `fssc/readiness` | build.py, __main__.py | Checklist CSV et rapport Markdown | evidence |
| `fssc/learning` | content.py, progress.py, providers.py | Leçons, quiz, progression, formations externes | clauses (titres) |
| `fssc/ai` | budget.py, client.py, retrieval.py | Budget, appel HTTP Claude (bibliothèque standard), extraits | index, api_usage |
| `app` | main.py, views.py | Interface Streamlit (8 pages) | tous les modules |

## 3. Schéma de la base (état vérifié le 2026-12-03)

| Table | Colonnes | Créée par |
|---|---|---|
| `documents` | rel_path, size_bytes, modified, status, error, passages, processed_at | index/store.py |
| `passages` (FTS5) | text, rel_path, location (+ tables auxiliaires passages_*) | index/store.py |
| `clauses` | referentiel, numero, titre, extrait, source, page, statut | clauses/build.py |
| `findings` | id, annee, referentiel, clause, constat, gravite, source, remarque, statut (texte libre) | evidence/registry.py |
| `evidence_links` | id, referentiel, numero, rel_path, location, statut (propose / confirme / rejete), date_preuve, source_date, confirme_le, note, second_confirme_le | evidence/registry.py (+ migration 1) |
| `api_usage` | id, created_at, model, input_tokens, output_tokens, cost_usd, purpose | ai/budget.py |
| `learning_progress` | lesson_id, best_score, total, last_at | learning/progress.py |
| `audit_log` | id, created_at, operator, action, entity, entity_id, detail | core/audit.py (migration 1) |
| `schema_migrations` | id, version, name, status, started_at, finished_at, error | core/migrations.py |

Relations :
- `evidence_links` se rattache à `clauses` par le couple (referentiel, numero).
- `findings` se rattache à `clauses` par le seul champ `clause` (sans référentiel).
- `documents.rel_path` est la clé qui relie les passages, les preuves et les fichiers.
- Aucune relation n'existe entre `clauses` et `documents` autre que par `evidence_links`.

Valeur de `user_version` : 1.

## 4. Flux de données clés

1. **Preuve** : recherche → `propose_link` (statut propose) → confirmation humaine avec date écrite (`confirm_link`) → seconde confirmation (`second_confirm`). Chaque confirmation ou rejet passe par `audit.log_action`.
2. **Lacune** : `registry.gaps` exclut les titres de chapitre (`chapter_clauses`) et calcule : sans preuve, preuve ancienne (> 365 jours), CAR non close.
3. **IA** : question → `retrieval.retrieve` (FTS, 6 extraits au plus, 800 caractères chacun) → estimation des jetons → contrôle du plafond → appel → `budget.record`.
4. **Démarrage** : `app/main.py` appelle `startup.run_startup()` une fois par processus : sauvegarde quotidienne, puis migrations en attente (avec sauvegarde préalable).
5. **Rapports** : `readiness.generate` lit la base et écrit dans `reports/`.

## 5. Interface (8 pages)

Tableau de bord, Recherche, Matrice exigences–preuves, Suivi CAR, Lacunes, Formation, Assistant IA, Paramètres.
Les pages Suivi CAR et Paramètres sont en lecture seule.

## 6. Tests

109 tests (`tests/`), tous réussis le 2026-12-03 : extraction, indexation, inventaire, lacunes, preuves, seconde confirmation, IA, readiness, apprentissage, sauvegarde, migrations, restauration, confidentialité, audit.

## 7. Ce qui manque à l'architecture actuelle

- Référentiel ISO 22002 et couverture complète de FSSC v7 (seule la section 2.5 est structurée).
- Métadonnées des exigences (édition, source, page, catégorie, applicabilité).
- Modèle de l'usine (zones, lignes, équipements, dangers, mesures).
- Cycle de vie des documents (brouillon, revue, approuvé, obsolète) et historique des révisions.
- Gestion des utilisateurs et des droits.
- Mode atelier (cas pratiques, évaluation des réponses).
- Cache, routage de modèles, validation des citations pour l'IA.
