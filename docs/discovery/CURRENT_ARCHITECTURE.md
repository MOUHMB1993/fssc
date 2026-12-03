# Architecture actuelle

Date : 2026-12-03. Décrit l'état réel du code, tel qu'inspecté.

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
        ├──► fssc/clauses  ──► clauses (63 exigences)
        ├──► fssc/gap      ──► indices de recherche (hints.py, analysis.py)
        ├──► fssc/evidence ──► findings, evidence_links (propose, confirm, reject)
        ├──► fssc/readiness ──► reports/checklist_*.csv, rapport_preparation_*.md
        ├──► fssc/learning ──► learning_progress (contenu dans content.py)
        └──► fssc/ai       ──► api_usage (budget, client Claude, retrieval)
                │
                ▼
        app/main.py + app/views.py  (Streamlit, 8 pages)
```

## 2. Modules et responsabilités

| Module | Fichiers principaux | Rôle | Dépendances |
|---|---|---|---|
| `fssc/inventory` | scanner.py, handling.py, reports.py, pdf_probe.py | Inventaire en lecture seule, sonde PDF | pymupdf |
| `fssc/extract` | extractors.py | Extraction de texte et de tables par type | pymupdf, python-docx, openpyxl, python-pptx, zipfile |
| `fssc/index` | store.py | Schéma `documents` et `passages` (FTS5), recherche | sqlite3 |
| `fssc/clauses` | parser.py, build.py | Construction de la table `clauses` | — |
| `fssc/gap` | hints.py, analysis.py | Mots-clés et recherche de candidats | index |
| `fssc/evidence` | registry.py, propose.py, __main__.py | Liens, confirmations, rejets, CAR, lacunes | index, clauses |
| `fssc/readiness` | build.py, __main__.py | Checklist CSV et rapport Markdown | evidence |
| `fssc/learning` | content.py, progress.py, providers.py | Leçons, quiz, progression, formations externes | clauses (titres) |
| `fssc/ai` | budget.py, client.py, retrieval.py | Budget, appel HTTP Claude (urllib), extraits | index, api_usage |
| `app` | main.py, views.py | Interface Streamlit, pages | tous les modules |

## 3. Schéma de la base (état vérifié)

| Table | Colonnes clés | Créée par |
|---|---|---|
| `documents` | chemin, type, taille, nombre de passages | `index/store.py` |
| `passages` (FTS5) | texte, rel_path, location | `index/store.py` |
| `clauses` | referentiel, numero, titre | `clauses/build.py` |
| `findings` | annee, referentiel, clause, constat, gravite, source, remarque, statut ; UNIQUE(annee, clause, constat) | `evidence/registry.py` |
| `evidence_links` | referentiel, numero, rel_path, location, statut (propose / confirme / rejete), date_preuve, source_date, confirme_le, second_confirme_le, note | `evidence/registry.py` (+ colonne ajoutée à la volée) |
| `api_usage` | created_at, model, input_tokens, output_tokens, cost_usd, purpose | `ai/budget.py` |
| `learning_progress` | lesson_id, best_score, total, last_at | `learning/progress.py` |

Relations : `evidence_links` se rattache à `clauses` par le couple (referentiel, numero). `findings` se rattache à `clauses` par `clause` (numéro seul, sans référentiel).

## 4. Flux de données clés

1. **Preuve** : recherche → `propose_link` (statut propose) → confirmation humaine avec date écrite (`confirm_link`) → seconde confirmation (`second_confirm`).
2. **Lacune** : `registry.gaps` exclut les titres de chapitre (`chapter_clauses`) et calcule : sans preuve, preuve ancienne (> 365 jours), CAR non close.
3. **IA** : question → `retrieval.retrieve` (FTS, 6 extraits max, 800 caractères chacun) → estimation → contrôle du plafond → appel → `budget.record`.
4. **Rapports** : `readiness.generate` lit la base et écrit dans `reports/`.

## 5. Interface (8 pages)

Tableau de bord, Recherche, Matrice exigences–preuves, Suivi CAR, Lacunes, Formation, Assistant IA, Paramètres.

## 6. Tests

83 tests dans `tests/` : extraction, indexation, classification, inventaire, lacunes, preuves, IA, readiness, apprentissage, seconde confirmation.

## 7. Ce qui manque à l'architecture actuelle

- Modèle des usines (zones, lignes, équipements, points de contrôle).
- Cycle de vie des documents (brouillon, revue, approuvé, obsolète) et historique des révisions.
- Sauvegarde et restauration.
- Gestion des utilisateurs et des droits.
- Migrations versionnées.
- Mode « application en atelier » (exercices sur cas réels).
