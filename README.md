# Assistant FSSC 22000 — SOBCO

Application locale d'aide à la préparation de l'audit FSSC 22000 (v7).

## Règle absolue
Le dossier source `D:\8-FSSC 22000 UOM 2026` est **en lecture seule**. L'application ne crée, modifie, renomme ni supprime aucun fichier dans ce dossier.

## Installation (Phase 0)
Python 3.12 installé pour le compte utilisateur, dans l'environnement `.venv` :

```powershell
D:\FSSC_Assistant\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Phase 1 — Inventaire
Lancer `run_inventory.bat` (double-clic), ou :

```powershell
D:\FSSC_Assistant\.venv\Scripts\python.exe -m fssc.inventory --source "D:\8-FSSC 22000 UOM 2026" --out "D:\FSSC_Assistant\reports"
```

Chaque exécution crée un dossier `reports\inventory_AAAAMMJJ_HHMMSS\` contenant :
- `inventory.csv` — un fichier par ligne, avec chemin, taille, date, dossier principal et traitement prévu (séparateur `;`, UTF-8 avec BOM pour Excel).
- `errors.csv` — les dossiers ou fichiers qui n'ont pas pu être lus.
- `summary.json` — totaux par extension, par dossier et par traitement, plus les doublons probables.

Les journaux sont dans `logs\`.

## Traitement prévu (catégories)
| Catégorie | Signification |
|---|---|
| Extraction directe | PDF, docx, xlsx, pptx, vsdx |
| Conversion nécessaire | doc, xls, msg, vsd, odt (converti avant lecture) |
| Image (preuve visuelle) | jpg, jfif, png… |
| Non traité | vidéo, archives rar/zip |
| Fichier temporaire / système | `~$…`, Thumbs.db |
| Type inconnu | autres extensions |
