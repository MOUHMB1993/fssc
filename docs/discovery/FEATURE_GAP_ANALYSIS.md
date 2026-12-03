# Analyse des écarts fonctionnels

Date : 2026-12-03. Classement : **EXISTS** (déjà implémenté et vérifié), **PARTIAL** (implémenté mais incomplet), **MISSING** (absent), **NEEDS_VALIDATION** (implémenté, pas assez vérifié).

## A. Standards & Knowledge Engine

| Fonctionnalité demandée | Statut | Constat |
|---|---|---|
| Registre principal des exigences (FSSC v7, ISO 22000, ISO 22002, exigences additionnelles) | PARTIAL | 63 entrées : ISO 22000 (partielle, sous-clauses incomplètes) et FSSC v7 §2.5. Aucune entrée ISO 22002. |
| Identifiant d'exigence | PARTIAL | Clé (référentiel, numéro). Pas d'identifiant stable indépendant. |
| Norme, édition et date de publication | MISSING | Le référentiel est une chaîne de texte libre. |
| Numéro de clause et référence source | PARTIAL | Numéro présent. Page source non stockée dans `clauses`. |
| Explication pédagogique par exigence | PARTIAL | Seulement 12 leçons, qui couvrent environ 20 clauses. |
| Applicabilité à l'usine | MISSING | Aucun champ. |
| Documents et preuves liés | PARTIAL | Via `evidence_links`, pas de table de liens exigence–document séparée. |
| Statut de vérification | PARTIAL | Statut de preuve seulement, pas de statut de l'exigence elle-même. |
| Séparation des 4 catégories (officiel, pédagogique, IA, recommandation usine) | MISSING | Aucun marquage dans les données. |
| Vérification des éditions et de l'applicabilité des normes | MISSING | Aucun contrôle. |

## B. Document Management System

| Fonctionnalité | Statut | Constat |
|---|---|---|
| Inventaire des documents | EXISTS | 2 306 fichiers, lecture seule. |
| Extraction (PDF, DOCX, XLSX, PPTX, VSDX) | EXISTS | 1 715 fichiers traités, 0 erreur. |
| Recherche plein texte | EXISTS | FTS5, 18 140 passages. |
| Types de documents (procédures, PRP, HACCP, etc.) | PARTIAL | Classification par dossier, pas de catégorie métier. |
| Cycle de vie (brouillon, revue, approuvé, obsolète) | MISSING | |
| Code, titre, propriétaire, version, dates, approbation | MISSING | |
| Historique des révisions et journal des modifications | MISSING | |
| Préservation des versions originales | PARTIAL | Les fichiers sources sont préservés (lecture seule). Pas de gestion des versions logiques. |
| Revue IA d'un document | MISSING | |
| Garantie qu'une IA n'écrase pas un document approuvé | NEEDS_VALIDATION | Aucune écriture IA n'existe aujourd'hui, donc la règle n'est pas encore nécessaire. |

## C. Factory Knowledge & Operations

| Fonctionnalité | Statut | Constat |
|---|---|---|
| Modèle des zones, étages, lignes et équipements | MISSING | |
| Équipements listés (FOX01, FOX02, HOLLOW, HEBENSTREIT 01/02, etc.) | MISSING | Mentionnés dans les documents, pas dans une table. |
| Filtres, aimants, détecteurs de métaux, manomètres, cuves | MISSING | |
| Chaîne Zone → Ligne → Équipement → Danger → Mesure → Exigence → Document → Preuve | MISSING | Seules les chaînes Exigence → Document → Preuve existent. |
| Carte interactive par étage | MISSING | |

## D. FSSC Academy

| Fonctionnalité | Statut | Constat |
|---|---|---|
| Leçons structurées | PARTIAL | 12 leçons, 36 questions, contenu en Python. |
| Quiz et score | EXISTS | Meilleur score conservé. |
| Progression (terminée, en cours, dernière position) | PARTIAL | Seul le meilleur score est conservé. Pas de « dernière position » ni d'état « ouverte ». |
| Historique des évaluations | MISSING | Une seule ligne par leçon. |
| Apprentissage adaptatif, lacunes, recommandations | MISSING | |
| Cas pratique et évaluation par rubrique | MISSING | |
| Compétence théorique et pratique séparées | MISSING | |
| Lien vers documents de l'usine | PARTIAL | Preuves confirmées affichées ; documents de procédures non liés. |

## E. Factory Application Mode

| Fonctionnalité | Statut | Constat |
|---|---|---|
| Cas réel (exemple : filtration) | MISSING | |
| Évaluation IA d'une réponse d'apprenant | MISSING | |
| Génération d'exercices ciblés | MISSING | |

## F. AI Assistant & RAG

| Fonctionnalité | Statut | Constat |
|---|---|---|
| Recherche dans les documents (extraits) | EXISTS | 6 extraits, 800 caractères, FTS. |
| Réponses citées | PARTIAL | Consigne demandant les citations. Pas de validation des citations retournées. |
| Filtrage de pertinence et priorisation des sources | PARTIAL | Classement FTS seulement. |
| Recherche dans les exigences officielles | PARTIAL | Le référentiel FSSC v7 est indexé comme document, pas comme exigences structurées. |
| Limites de contexte | EXISTS | Extraits limités. |
| Cache des réponses | MISSING | |
| Routage de modèles (simple / complexe) | MISSING | Un seul modèle (Haiku 5.5). |
| Estimation des jetons | EXISTS | Estimation à 3,5 caractères par jeton. |
| Journal d'usage | EXISTS | `api_usage`. |
| Plafond mensuel | EXISTS | 10 $, appliqué avant appel. |
| Clé API protégée | EXISTS | Variable d'environnement. |
| Historique des questions | MISSING | |
| Préparation de questions d'audit | MISSING | |
| Génération de cas pratiques | MISSING | |
| Évaluation de réponses d'apprenants | MISSING | |

## G. Base de données et intégrité

| Fonctionnalité | Statut | Constat |
|---|---|---|
| SQLite + FTS5 | EXISTS | |
| Migrations versionnées | MISSING | `user_version` = 0. |
| Sauvegarde et restauration | MISSING | |
| Récupération après opération interrompue | PARTIAL | Transactions simples (commit en fin d'opération). Pas de procédure formelle. |
| Compatibilité ascendante | PARTIAL | Colonne ajoutée à la volée. |
| Tables proposées (factory_areas, equipment, documents, revisions, etc.) | MISSING | Non créées (attendu). |

## H. Interface

| Page demandée | Statut | Page existante |
|---|---|---|
| Tableau de bord | EXISTS | Tableau de bord |
| Standards & Requirements | PARTIAL | Matrice exigences–preuves (sans détail de l'exigence) |
| Document Management | MISSING | |
| Evidence Matrix | EXISTS | Matrice |
| Factory Map | MISSING | |
| FSSC Academy | EXISTS | Formation |
| Factory Application Mode | MISSING | |
| AI Assistant | EXISTS | Assistant IA |
| CAR & Corrective Actions | PARTIAL | Suivi CAR, lecture seule (modification impossible depuis l'interface) |
| Audit Readiness | PARTIAL | Génération par ligne de commande, pas de page |
| Settings & Administration | PARTIAL | Paramètres, lecture seule |

## I. Performance et hébergement

| Exigence | Statut | Constat |
|---|---|---|
| Exécution locale, 8 Go RAM | EXISTS | Aucun LLM local. |
| Traitement incrémental | PARTIAL | L'extraction ne traite pas les fichiers déjà indexés (à confirmer dans `index/__main__.py`). |
| Fonctionnement hors ligne | EXISTS | Tout sauf l'appel API. |
| Synchronisation | MISSING | Pas de synchronisation (aucun besoin actuel). |

## J. Synthèse

Les fonctions qui existent sont celles du cœur d'audit (inventaire, recherche, preuves, CAR, lacunes, budget IA). Les fonctions manquantes sont surtout celles de la gestion documentaire, de la modélisation de l'usine et du mode atelier.
