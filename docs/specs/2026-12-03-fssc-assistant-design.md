# Document de conception — Assistant Connaissances & Audit FSSC 22000 (SOBCO)

Date : 2026-12-03 · Statut : **approuvé par l'utilisateur**

## 1. Objectif et contexte

L'usine SOBCO (biscuits et gaufrettes) est certifiée FSSC 22000 par SGS depuis septembre 2024. Un audit de surveillance a eu lieu en 2025 avec des demandes d'action corrective (CAR). **Un audit est prévu dans quelques mois** selon le référentiel FSSC v7.

Objectif direct du projet : être prêt pour cet audit, c'est-à-dire :
- savoir quel élément du référentiel est couvert par quel document, et où se trouvent les lacunes ;
- prouver la clôture des non-conformités passées (2024 et 2025) ;
- retrouver n'importe quelle preuve en quelques secondes lorsque l'auditeur la demande.

Ensuite, et plus tard : un assistant IA qui répond à partir des documents de l'usine en citant la source, puis un module d'apprentissage.

## 2. Objectifs, non-objectifs, critères d'échec

**Objectifs (avant l'audit) :**
1. Inventaire complet et fiable du dossier de documents.
2. Recherche plein texte rapide dans tous les documents lisibles, avec le fichier et la page.
3. Liste des exigences (ISO 22000:2018, ISO 22002-1:2025 et ISO 22002-100:2025, exigences supplémentaires FSSC v7) reliée aux preuves.
4. Suivi des CAR 2024 et 2025 avec état de clôture et preuve.
5. Liste des lacunes (exigence sans preuve, ou preuve périmée, ou CAR non clôturée).
6. Assistant IA (RAG) qui répond uniquement à partir des documents, avec les références.

**Hors périmètre pour l'instant :** le module d'apprentissage (après l'audit), la lecture des vidéos, l'extraction des archives .rar/.zip, toute modification d'un document original.

**Considéré comme un échec, même si l'application fonctionne :**
- toute référence (exigence, page, fichier) inventée ou fausse ;
- toute modification, suppression ou déplacement d'un fichier du dossier source ;
- l'envoi de documents complets ou de dossiers à l'IA sans accord explicite ;
- une application lente ou qui consomme assez de mémoire pour ralentir l'ordinateur.

## 3. Contraintes (mesurées sur le poste réel)

| Élément | Valeur |
|---|---|
| Processeur | Intel Core i3-7100U (et non i5) |
| Mémoire | 7,9 Go |
| Disque | C : 6,2 Go libres · D : 12,8 Go libres |
| Python | non installé au départ, désormais Python 3.12.10 pour l'utilisateur |
| Office | Word, Excel, Outlook installés (utilisés pour convertir les anciens formats) |
| LibreOffice, Tesseract, git | non installés |
| Droits | compte **non administrateur** |
| Dossier source | `D:\8-FSSC 22000 UOM 2026` — 2 258 fichiers, environ 4 Go |

Types de fichiers : pdf 874 · docx 485 · xlsx 241 · jpg 213 · doc 181 · pptx 69 · jfif 58 · vsdx 45 · msg 18 · xls 16 · mp4 15 · odt 11 · jpeg 10 · rar 9 · vsd 2 (+ quelques autres).

Langue des documents : français. **Langue de l'application et de tous les rapports : français.**

## 4. Approches étudiées

| Approche | Description | Évaluation |
|---|---|---|
| **A — Préparation à l'audit d'abord (retenue)** | Inventaire → extraction et recherche → liste des exigences, preuves, CAR et lacunes → assistant IA → listes de contrôle et rapports → apprentissage | Utile pour l'audit dès les premières semaines ; l'IA s'appuie sur des exigences vérifiées |
| B — Ordre initial de la demande | Inventaire → classification → extraction → base → IA → apprentissage → audit | Le module d'audit arrive en dernier ; risque d'arriver à l'audit sans la partie la plus utile |
| C — IA d'abord sur tous les documents | RAG sur tout, et checklists et analyse d'écarts faites par questions à l'IA | Plus cher en jetons, références moins fiables sans liste d'exigences ; contraire aux priorités précision et coût |

L'utilisateur a choisi **A**.

## 5. Conception

### 5.1 Séparation source / application
- Dossier source **en lecture seule** : `D:\8-FSSC 22000 UOM 2026`. Rien n'y est écrit.
- Dossier de l'application : `D:\FSSC_Assistant` (code, base de données, rapports, journaux, copies converties temporaires).
- Tout est sur le disque D (C : presque plein).

### 5.2 Structure
```
D:\FSSC_Assistant\
  app\        pages Streamlit
  fssc\       code : inventory, extract, search, clauses, evidence, car, rag, ai_client, db
  data\       fssc.db (SQLite), cache, converted\ (copies temporaires de .doc/.xls)
  reports\    inventory_<date-heure>\ (inventory.csv, errors.csv, summary.json)
  logs\
  docs\       specs\, superpowers\plans\, README.md, PROJECT_STATUS.md
  tests\
  .venv\  requirements.txt  run_inventory.bat
```

### 5.3 Phases (chacune attend l'approbation de l'utilisateur)

**Phase 0 — Environnement :** Python 3.12 pour l'utilisateur, environnement virtuel, `requirements.txt`.

**Phase 1 — Inventaire :** parcours récursif, `inventory.csv` (chemin, nom, extension, taille, date, dossier principal, profondeur, longueur du chemin, traitement prévu), `summary.json` (totaux par extension, par dossier et par traitement, doublons probables), `errors.csv`. Pas de calcul de hash à cette phase. Chaque fichier reçoit un traitement prévu : extraction directe, conversion nécessaire, image, non traité, fichier temporaire ou système, type inconnu.

**Phase 2 — Extraction et recherche (classification allégée incluse) :**
- PDF : PyMuPDF page par page. Une page sans texte est signalée comme candidate à l'OCR (pas de traitement automatique).
- docx : python-docx (paragraphes et tableaux). xlsx : openpyxl, feuille par feuille, en lecture seule.
- doc, xls, msg : conversion via Word, Excel et Outlook (COM) vers `data\converted\`, puis extraction. L'original n'est pas touché.
- pptx : python-pptx. vsdx : lecture du XML contenu dans le fichier. odt : odfpy, ou ignoré s'il y en a peu.
- Images (jpg, jfif, png, environ 280) : enregistrées comme preuves (nom, chemin, date), sans OCR par défaut.
- Traitement par petits lots, reprise possible après interruption.
- Détection des doublons : d'abord nom et taille, hash seulement pour les candidats.
- Détection des versions : depuis le nom (V1, V2, v6, année) et la date ; rapport des « anciennes versions probables », sans suppression.
- Classification par dossier principal (00 à 25) et mots-clés → catégorie (PRP, HACCP, audit, étalonnage, formation, réglementaire…).
- Type de source par document : norme officielle / exigence légale / procédure interne. Proposition automatique, corrigée par l'utilisateur.
- Index SQLite FTS5 (tokenizer `unicode61 remove_diacritics 2`, pour le français).
- Résultat de recherche : extrait + fichier + page ou feuille + bouton d'ouverture du fichier original.

**Phase 3 — Exigences, preuves, CAR et lacunes (cœur de l'application avant l'audit) :**
- **Liste des exigences** (table `clauses`) : numéro, titre, référentiel, texte court, source (fichier + page). Construite par Python à partir des copies du référentiel présentes dans le dossier (ISO 22000:2018, ISO/TS 22002-1 :2025 et ISO/TS 22002-100 :2025 en français, FSSC v7 en français, « exigence supplémentaire FSSC22000.xlsx », « PRP.xlsx »), puis **revue par l'utilisateur**. Aucune exigence n'est ajoutée depuis la mémoire d'une IA.
- **Matrice des preuves** (table `evidence_links`) : exigence ↔ fichier (+ page). Statut : proposé / confirmé / rejeté, date de la preuve. La proposition est automatique (recherche plein texte à partir des mots de l'exigence et du dossier), **la confirmation est manuelle**.
- **Suivi des CAR** (table `findings`) : provenant des rapports SGS et des plans d'action 2024 et 2025 : référence, exigence, description, action, responsable, statut, preuve. Saisie initiale par extraction automatique puis revue par l'utilisateur.
- **Lacunes :** exigence sans preuve confirmée, preuve plus ancienne que 12 mois (seuil modifiable), CAR non clôturée.
- **Date de la preuve :** d'abord la date écrite dans le document ou dans son nom, confirmée par l'utilisateur lors de la validation du lien. La date de modification du fichier sert seulement de secours et est marquée « non confirmée ».
- Export Excel de la matrice et des lacunes.

**Phase 4 — Assistant IA (RAG) :**
- Recherche locale (FTS5 d'abord ; recherche sémantique avec sqlite-vec ou un petit modèle d'embeddings seulement après test de mémoire).
- Seuls les meilleurs passages sont envoyés à l'IA (limite réglable, par exemple 6 passages ou environ 3 000 jetons).
- La réponse distingue : texte de l'exigence / exigence légale / procédure interne / explication de l'IA, avec une référence pour chaque affirmation.
- Si les preuves sont insuffisantes : avertissement explicite au lieu d'une réponse.
- Fournisseur **Claude (Anthropic)** par défaut, via une couche `ai_client` interchangeable (OpenAI ou autre). Clé API saisie par l'utilisateur lors de la phase 4, stockée dans le gestionnaire d'identifiants Windows (keyring), jamais dans le code.
- Estimation des jetons avant chaque envoi, journal de consommation `api_usage`, cache pour les questions répétées, **plafond mensuel de 10 USD** (modifiable dans Paramètres ; l'envoi s'arrête à ce plafond). Aucun traitement IA en masse sans accord.
- Envoi de **courts extraits** autorisé par la politique de l'entreprise (confirmé par l'utilisateur).

**Phase 5 — Listes de contrôle et rapports :** liste de contrôle par exigence ou par section générée depuis la matrice, registre des preuves, suivi des actions correctives, rapport de préparation (Word, Excel ou PDF).

**Phase 6 — Apprentissage (après l'audit) :** explications des exigences et exemples pour une usine de biscuits et gaufrettes, en français.

**Tests (à chaque phase) :** précision de l'extraction sur un échantillon, justesse des références, 30 à 50 questions de référence dont la réponse est connue (pour mesurer les hallucinations), mesure de la mémoire et du temps sur ce poste.

### 5.4 Interface (Streamlit, français)
Pages de la première version : Tableau de bord · Recherche · Matrice exigences–preuves · Suivi NC/CAR · Lacunes · Assistant IA (phase 4) · Paramètres.
Les autres pages de la demande initiale (Bibliothèque, Apprendre FSSC, Rapports…) viendront ensuite.
Lancement local par `run.bat`, qui ouvre le navigateur sur localhost.

### 5.5 Règles permanentes
- Aucune écriture dans le dossier source.
- Aucune référence inventée : chaque référence vient de la base de données.
- Demander avant toute suppression, toute installation et tout appel IA en masse.
- README.md, PROJECT_STATUS.md et requirements.txt à jour.
- Erreurs enregistrées dans `logs\`.
- **Rapports, documents et interface en français.**

## 6. Laissé à l'appréciation de l'exécutant
- Noms détaillés des tables et des colonnes, découpage des modules, taille des lots et des passages.
- Bibliothèque pour odt et méthode de lecture des vsdx.
- Présentation visuelle de l'interface, dans un style professionnel et sobre.
- Méthode de test.

## 7. Décisions prises après relecture

### 7.1 Ce qui a été trouvé dans le dossier
- Copies complètes en français : `FSSC-22000-Scheme-Version-6-FR.pdf` (v6 uniquement ; **aucune v7 dans le dossier**), `ISO 22000 v 2018 Fr.pdf`, `ISO-TS 22002-1 2009 fr.pdf`, et **ISO 22002-1:2025 et ISO 22002-100:2025** (en, fr, ar) dans `2 docuemnt audite et reference FSSC22000\FSSC22000 -2025\ISOTS 22002 2025\`.
- Fichiers utiles pour la liste des exigences : `exigence suplimentaire FSSC22000.xlsx`, `PRP.xlsx`, grille d'auto-évaluation ISO 22000 v2018.
- Textes juridiques algériens (loi 09-03, décret exécutif 17-140, arrêté interministériel de 2020) et Codex (CXC 1, CXG 69).
- Résultats 2024 : `25-plan audits +Rapport + plan daction+FDA\6-FSSC Raport 2024 et certification\` et `7-plan d'action audit FSSC22000 2024\`. Résultats 2025 : dossier 17 (certaines pièces sont dans des fichiers `.rar`, extraites seulement avec votre accord, ou ignorées).
- Le compte utilisateur **n'est pas administrateur**.

### 7.2 Décisions de l'exécutant (modifiables)
- **Calendrier :** les phases 0 à 3 en priorité, environ 6 semaines. La phase 2 est allégée : classification, détection des versions et des doublons sous forme de rapport simple.
- **Installation sans droits administrateur :** Python pour l'utilisateur uniquement.
- **Niveau de détail des exigences :** le sous-article (par exemple 8.5.1.2) est l'unité de liaison avec les preuves ; le texte « shall » est conservé pour la revue. On commence par les chapitres 4 à 10 d'ISO 22000 et les exigences supplémentaires de FSSC v7, puis les PRP.
- **Changements du dossier source :** on suppose qu'il évoluera avant l'audit. Nouveau parcours incrémental (chemin, taille, date de modification) ; le hash n'est calculé que pour les fichiers liés à une preuve confirmée, afin de les suivre s'ils sont déplacés ou renommés.
- **Utilisateurs :** un seul utilisateur sur ce poste, Streamlit sur localhost uniquement. Chaque confirmation est enregistrée avec sa date.

### 7.3 Questions réglées
1. **Référentiel PRP de l'audit :** ISO 22002-1:2025, avec ISO 22002-100:2025 (choix de l'utilisateur).
2. **Envoi de documents à une IA externe :** autorisé pour des extraits (choix de l'utilisateur). Fournisseur par défaut : Claude, plafond 10 USD/mois.
3. **Référentiel de l'audit :** FSSC v7 (choix de l'utilisateur). **Document v7 non fourni** : il faudra le télécharger ou le déposer dans le dossier avant la phase 3. Le téléchargement depuis le navigateur intégré a échoué (site bloqué) ; l'utilisateur doit le déposer lui-même.

**Statut : approuvé. Les phases 0 et 1 sont en cours d'exécution.**
