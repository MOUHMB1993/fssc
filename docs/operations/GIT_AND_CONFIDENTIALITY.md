# Git et confidentialité

Dernière mise à jour : 2026-12-03 (phase 0b).

## État Git

- **Dépôt local : non initialisé.** Git n'est pas installé sur cette machine (commande `git` introuvable). Aucune configuration globale n'a été modifiée.
- **Identité Git : non configurée** (`user.name` et `user.email` vides). Elle doit être définie par l'utilisateur, localement au projet, avant le premier commit.
- **Aucun dépôt distant** n'est configuré. Rien n'est publié.

Pour finaliser, après installation de Git (à approuver) et configuration de l'identité :

```powershell
cd D:\FSSC_Assistant
git init
git status --short
git ls-files --others --exclude-standard
```

Revoir la liste avant tout commit. Vérifier qu'aucun fichier de `data/`, `backups/`, `reports/`, `logs/`, `referentiels/` ni de contrat n'apparaît.

## Règles d'exclusion (`.gitignore`)

| Catégorie | Motif | Raison |
|---|---|---|
| Environnement Python | `.venv/`, `__pycache__/` | Recréable |
| Secrets | `.env`, `*.key`, `*.pem`, `secrets/`, `credentials*`, `.claude/` | Jamais versionnés |
| Bases de données | `*.db`, `*.db-journal`, `*.db-wal`, `*.db-shm`, `*.tmp` | Données de l'usine et journaux |
| Sauvegardes | `backups/` | Copies de la base |
| Données | `data/` | Base, copies convertis (contrats inclus) |
| Sorties | `reports/`, `logs/` | Peuvent décrire des constats confidentiels |
| Normes | `referentiels/` | PDF de normes protégées, non redistribuables |
| Contrats | `*contrat*`, `*Contrat*`, `*CONTRAT*`, `*licence*`, `*LICENCE*`, `*cahier*des*charges*`, `*qualipro*`, `*QUALIPRO*`, `*CDC*`, `*FIDELITE*` | Documents contractuels |
| Fichiers Office temporaires | `~$*` | Verrous de fichiers |

Les noms de contrats détectés par l'application sont listés dans `fssc/core/confidentiality.py` (`CONTRACT_MARKERS`). Vérifier leur liste avec :

```powershell
python -m fssc.core confidentialite
```

## Ce qui reste suivi par Git (une fois initialisé)

Code source (`fssc/`, `app/`, `tests/`), `docs/`, `PROJECT_STATUS.md`, `README.md`, `requirements.txt`, `run.bat`, `run_inventory.bat`, `.gitignore`.

## Contrats : ce qui est fait et ce qui ne l'est pas

**Fait :**
- Les contrats trouvés dans `data/converted/` ne sont pas versionnés (motifs `data/`, contrats).
- Aucune sauvegarde de fichiers n'est faite pour `data/converted/`.
- Aucun fichier contractuel n'a été supprimé, déplacé, renommé ni modifié.

**Constat sur l'index (base SQLite) :** cinq documents contractuels du dossier source ont été indexés, avec leurs passages :

- `4-management\...\CONTRAT DE FIDELITE ENR-GRH-22_1605169740.docx`
- `7.Programme pré requis\11.PRP Stockage et transport\contrat prestataire transport\CDC transport Numilog- 2021-2022.docx`
- `...\CDC transport route PALMARY 2020.docx`
- `...\Contrat Warehousing SOBCO PALMARY MARSLOG.docx`
- `...\Contrat transport SOBCO-NUMILOG-2021-22 FINAL.docx`

Ces passages sont donc **présents dans la base** et **dans chaque sauvegarde** de `fssc.db`. Les contrats ne sont donc pas exclus des sauvegardes de la base.

**Pourquoi rien n'a été supprimé :** retirer ces passages modifierait l'index FTS5 et les résultats de recherche ; c'était interdit sans accord explicite. Aucun filtrage destructif n'a été appliqué.

**Propositions (à approuver) :**
1. Exclure les documents contractuels de l'indexation future (règle dans `fssc/index`), et retirer leurs passages existants par une migration dédiée, après sauvegarde et accord.
2. Ou accepter le risque, en stockant les sauvegardes de la base dans un emplacement protégé.
3. Dans les deux cas, documenter la décision dans `PROJECT_STATUS.md`.

## Limites

- Git n'est pas installé : aucun historique n'existe encore.
- La confidentialité repose sur des motifs de noms de fichiers. Un contrat renommé sans marqueur ne sera pas détecté.
- L'identité de l'opérateur (voir `fssc/core/audit.py`) n'est pas une authentification.
