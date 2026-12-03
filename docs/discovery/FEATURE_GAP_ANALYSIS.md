# Analyse des écarts fonctionnels (v2)

Date : 2026-12-03. Légende :
- **EXISTS** : implémenté et vérifié.
- **PARTIAL** : implémenté mais incomplet.
- **MISSING** : absent.
- **NEEDS_VALIDATION** : implémenté, mais pas assez vérifié.

Les statuts tiennent compte de la phase 0b (sauvegardes, migrations, journal d'audit, Git).

## A. Standards & Knowledge Engine

| Fonctionnalité | Statut | Constat |
|---|---|---|
| Registre des exigences : ISO 22000:2018 | PARTIAL | 42 entrées ; sous-articles 8.5.x et 8.9.x non entièrement listés. |
| Registre : FSSC v7 (exigences additionnelles) | PARTIAL | 21 entrées (§2.5) ; §2.1 à 2.4 et parties 3+ non structurées. |
| Registre : ISO 22002-1:2025 et ISO 22002-100:2025 | MISSING | Aucune entrée dans `clauses`. Sources présentes dans le dossier, extraction FR de mauvaise qualité (F3). |
| Registre : PRP / PRPo / CCP / HACCP (texte de référence) | MISSING | Pas de référence structurée ; seulement des leçons. |
| Identifiant stable d'exigence | PARTIAL | Clé composite (référentiel, numéro) ; pas d'identifiant propre. |
| Édition et date de publication | MISSING | Le référentiel est un texte libre. |
| Numéro de clause et source | PARTIAL | Numéro et source présents ; page présente dans la table mais pas renseignée partout (à vérifier). |
| Explication pédagogique par exigence | PARTIAL | 12 leçons couvrant environ 20 clauses. |
| Applicabilité à l'usine | MISSING | Aucun champ. |
| Liens exigence ↔ document | PARTIAL | Via `evidence_links` uniquement (pas de table dédiée). |
| Statut de vérification de l'exigence | PARTIAL | Statut de preuve seulement, pas de statut de l'exigence. |
| Séparation des quatre catégories (officiel, pédagogique, IA, recommandation usine) | MISSING | Aucun marquage dans les données. |
| Vérification des éditions et de l'applicabilité | MISSING | Aucun contrôle automatique ni manuel enregistré. |

## B. Document Management System

| Fonctionnalité | Statut | Constat |
|---|---|---|
| Inventaire en lecture seule | EXISTS | 2 306 fichiers, 0 erreur. |
| Extraction PDF, DOCX, XLSX, PPTX, VSDX | EXISTS | 1 715 fichiers traités. |
| Recherche plein texte | EXISTS | FTS5, 18 140 passages. |
| Types métier (procédure, instruction, HACCP, PRP/PRPo/CCP, spécification, fiche, enregistrement de suivi, rapport d'audit, NC, plan d'action, preuve photo) | PARTIAL | Classement par dossier et mots-clés ; pas de catégorie métier enregistrée. |
| Cycle de vie (brouillon, revue, approuvé, obsolète) | MISSING | |
| Code, titre, service, propriétaire, version, dates, approbation | MISSING | `documents` ne contient que le chemin, la taille, la date de modification et le statut d'extraction. |
| Historique des révisions et journal des modifications | MISSING | |
| Conservation des versions originales | PARTIAL | Fichiers sources préservés (lecture seule) ; pas de gestion des versions logiques. |
| Revue IA d'un document (analyse, comparaison, proposition) | MISSING | |
| Garantie : l'IA n'écrase jamais un document approuvé | NEEDS_VALIDATION | Aucune écriture IA n'existe ; la règle sera nécessaire dès la phase de révision. |
| Photos comme preuves | PARTIAL | Images inventoriées (environ 280) ; pas d'OCR ni de lien vers une exigence. |

## C. Factory Knowledge & Operations

| Fonctionnalité | Statut | Constat |
|---|---|---|
| Zones, étages, lignes, équipements | MISSING | Aucun modèle. |
| Équipements cités (FOX01, FOX02, HOLLOW, HEBENSTREIT 01 et 02, tartinage, rework, broyage du sucre, traitement d'eau, magasins) | MISSING | Non présents dans le code. Leur présence dans les documents source n'est **pas vérifiée** à ce stade : à confirmer avant toute saisie. |
| Filtres, aimants, détecteurs de métaux, plexiglas, verre, manomètres, cuves, mélangeurs, convoyeurs | MISSING | Aucune table. |
| Chaîne Zone → Ligne → Équipement → Danger → Mesure → Exigence → Document → Preuve | MISSING | Seule la chaîne Exigence → Document → Preuve existe. |
| Points de surveillance et limites | MISSING | Aucune donnée ; ne doivent pas être inventés. |
| Carte interactive par étage | MISSING | |

## D. FSSC Academy

| Fonctionnalité | Statut | Constat |
|---|---|---|
| Parcours structuré (12 semaines) | PARTIAL | 12 leçons, 36 questions, contenu en Python. |
| Quiz et score | EXISTS | Meilleur score conservé. |
| Progression : terminée, en cours, dernière position | PARTIAL | Une ligne par leçon ; pas de dernière position ni d'état « ouverte ». |
| Historique des évaluations | MISSING | |
| Terminée seulement après évaluation réussie | MISSING | Aujourd'hui, une leçon se « termine » au premier score enregistré ; à vérifier dans `views.learning`. |
| Structure en 10 parties (objectifs, exigences, explication, exemples, cas usine, évaluation, références, documents liés, compétence) | MISSING | Le contenu actuel couvre objectifs, explication et quiz seulement. |
| Apprentissage adaptatif (lacunes, recommandations) | MISSING | |
| Compétence théorique et pratique séparées | MISSING | |
| Lien vers documents de l'usine | PARTIAL | Preuves confirmées affichées ; procédures non liées. |
| Arabe | MISSING | Demandé « où utile » : interface et contenu en français seulement. |

## E. Factory Application Mode

| Fonctionnalité | Statut | Constat |
|---|---|---|
| Cas réel (exemple : PRPo filtration, avec 2 mm et 5 mm à vérifier) | MISSING | Les valeurs ne sont pas vérifiées dans les documents d'usine : elles ne doivent pas être utilisées telles quelles. |
| Étapes : comprendre, exemple d'usine, cas réel, évaluation IA, documentation, compétence | MISSING | |
| Évaluation d'une réponse selon une grille fixe | MISSING | |
| Exercices générés pour les points faibles | MISSING | |

## F. AI Assistant & RAG

| Fonctionnalité | Statut | Constat |
|---|---|---|
| Recherche de passages (FTS) et extraits | EXISTS | 6 extraits au plus, 800 caractères. |
| Réponses avec citations | PARTIAL | Consigne demandant les citations ; **pas de validation** des citations renvoyées. |
| Filtrage de pertinence, priorisation des sources | PARTIAL | Classement FTS seulement, sans priorité par type de source. |
| Recherche dans les exigences officielles | PARTIAL | FSSC v7 indexé comme document, pas comme exigences structurées. |
| Recherche dans les preuves | MISSING | |
| Indication des sources (officielle, légale, interne, IA) | MISSING | |
| Avertissement si preuves insuffisantes | MISSING | |
| Cache des réponses | MISSING | |
| Routage de modèles | MISSING | Un seul modèle, `claude-haiku-5-5`. |
| Estimation des jetons | EXISTS | Estimation à 3,5 caractères par jeton. |
| Journal d'usage | EXISTS | `api_usage` (coût estimé et réel, sans contenu). |
| Plafond mensuel 10 $ | EXISTS | Vérifié avant appel. |
| Clé API protégée | EXISTS | Variable d'environnement, aucune clé dans le dépôt. |
| Historique des questions | MISSING | |
| Préparation de questions d'audit | MISSING | |
| Génération de cas pratiques | MISSING | |
| Évaluation de réponses d'apprenants | MISSING | |
| Tarifs des modèles | NEEDS_VALIDATION | Tarifs dans `budget.py` à confirmer sur la page officielle. |

## G. Base de données et intégrité

| Fonctionnalité | Statut | Constat |
|---|---|---|
| SQLite + FTS5 | EXISTS | |
| Migrations versionnées | EXISTS | Phase 0b : `user_version` = 1, migration 1. |
| Sauvegarde quotidienne et avant migration | EXISTS | 10 jours conservés. Même disque que la base. |
| Restauration explicite | EXISTS | Testée sur copie. |
| Récupération après interruption | PARTIAL | Migration reprise détectée ; pas de procédure pour les autres opérations. |
| Compatibilité ascendante | EXISTS | Migrations idempotentes. |
| Journal d'audit des confirmations | PARTIAL | `audit_log` créée et alimentée par les actions de confirmation ; 0 ligne au 2026-12-03 (aucune action depuis). |
| Utilisateurs et droits | MISSING | Opérateur = variable d'environnement, ce n'est pas une identité. |
| Tables proposées (factory_areas, equipment, documents_managed, etc.) | MISSING | À créer après validation. |

## H. Interface

| Page demandée | Statut | Page existante |
|---|---|---|
| 1. Tableau de bord | EXISTS | Tableau de bord (libellés tronqués à corriger) |
| 2. Standards & Requirements | PARTIAL | Matrice (pas de fiche détaillée par exigence) |
| 3. Document Management | MISSING | — |
| 4. Evidence Matrix | EXISTS | Matrice exigences–preuves |
| 5. Factory Map | MISSING | — |
| 6. FSSC Academy | PARTIAL | Formation |
| 7. Factory Application Mode | MISSING | — |
| 8. AI Assistant | PARTIAL | Assistant IA |
| 9. CAR & Corrective Actions | PARTIAL | Suivi CAR, lecture seule |
| 10. Audit Readiness | PARTIAL | Génération en ligne de commande ; pas de page |
| 11. Settings & Administration | PARTIAL | Paramètres, lecture seule |

## I. Performance et hébergement

| Exigence | Statut | Constat |
|---|---|---|
| Exécution locale, 8 Go de RAM | EXISTS | Aucun LLM local. Mesure réelle à faire sur le poste (i3, 7,9 Go). |
| Traitement incrémental de l'extraction | PARTIAL | À confirmer dans `index/__main__.py`. |
| Fonctionnement hors ligne | EXISTS | Sauf l'appel API. |
| Synchronisation | MISSING | Pas de besoin actuel. |

## J. Synthèse

Le cœur d'audit (inventaire, recherche, preuves, CAR, lacunes, budget IA, sauvegardes) existe. Ce qui manque pour la plateforme demandée : référentiels complets, gestion documentaire, modèle de l'usine, mode atelier et compétences. Ces éléments dépendent de données que l'utilisateur doit confirmer ou fournir.
