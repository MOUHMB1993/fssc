# Plan — Phase 2 : extraction et recherche

**Objectif :** extraire le texte des fichiers à extraction directe (PDF, docx, xlsx, pptx), l'enregistrer par passage avec sa source (fichier, page ou feuille, diapositive), et permettre une recherche plein texte.

**Périmètre :**
- Oui : PDF (PyMuPDF), docx (python-docx), xlsx (openpyxl, lecture seule), pptx (python-pptx), index SQLite FTS5, commande de recherche, traitement par lots avec reprise.
- Plus tard dans la phase 2 : conversion des doc, xls et msg via Word, Excel et Outlook (COM).
- Non : OCR (seulement signalé), images, vidéos, archives, IA.

**Règles :**
- Source en lecture seule. Aucune écriture dans `D:\8-FSSC 22000 UOM 2026`.
- Base dans `D:\FSSC_Assistant\data\fssc.db`.
- Un fichier n'est jamais chargé entièrement en mémoire : pages, feuilles ou diapositives une par une.
- Un fichier en erreur est enregistré avec son message et le traitement continue.

**Tâches :**
1. Extracteurs par format, chacun renvoyant une liste de passages `(page_ou_feuille, texte)`. Tests sur des fichiers créés pendant le test.
2. Base SQLite : table `documents` (fichier, statut, date de traitement, erreur) et table FTS5 `passages` (texte, fichier, emplacement).
3. Traitement par lots : ne traite que les fichiers absents ou en erreur, donc reprise possible après interruption.
4. Commande de recherche : affiche fichier, chemin, emplacement et extrait.
5. Exécution réelle sur les 1 715 fichiers à extraction directe, avec rapport d'erreurs en français.
6. Rapport en français et arrêt pour approbation de la phase 3.

**Hors phase 2 :** les 230 fichiers anciens (étape 4 ci-dessus, ou reportés), l'OCR, l'IA.
