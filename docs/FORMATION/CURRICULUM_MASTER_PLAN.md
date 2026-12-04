# Plan directeur du curriculum — Académie FSSC Assistant (version 2, corrigée)

> **Statut : PLANIFICATION UNIQUEMENT.** Ce document ne modifie ni le code, ni la base de données, ni l'historique des évaluations. Aucun ajout de contenu, aucune migration et aucun changement de règle de compétence ne doivent être faits avant l'approbation explicite de l'utilisateur.
>
> **Contenu pédagogique : non validé.** Tous les contenus existants et proposés doivent être relus par un auditeur FSSC 22000 qualifié avant utilisation en formation.

**Date de référence :** 2026-12-04
**Base de référence :** `data/fssc.db`, version de schéma 6 ; code `fssc/core/migrations.py`, `fssc/learning/content.py`, `fssc/learning/content_iso22000.py`
**Documents liés :** [CONTENT_GAP_ANALYSIS.md](CONTENT_GAP_ANALYSIS.md), `docs/learning/SOURCES_RECOMMANDEES.md`, `PROJECT_STATUS.md`

---

## Journal des corrections (version 2)

La version 1 contenait des erreurs que cette version corrige :

| Élément | Version 1 (erronée) | Version 2 (corrigée) |
|---|---|---|
| P1 | « Fondamentaux FSSC » | **P1 — Fondamentaux de la sécurité des denrées** (intitulé réel en base) |
| P4 | Proposé comme ISO 22002 | **P4 — FSSC 22000 version 7** (identité conservée ; contient déjà la défense et la fraude) |
| P5 | Proposé comme Food Defense / Food Fraud | **P5 — ISO 22002-1:2025 et ISO 22002-100:2025** (identité conservée) |
| P6 | « Audit et preuves » | **P6 — Management avancé de la sécurité des denrées** |
| P7 | « Cas pratiques simulés » | **P7 — Compétences professionnelles en audit** ; les scénarios pratiques sont intégrés dans les parcours concernés |
| Food Defense / Food Fraud | Placés dans P5 | **Restent dans P4** (module M4-1, leçon `s4-defense-fraude`) |
| Cartographie | Absente | Ajoutée (section 5) : parcours → modules → leçons existantes → ajouts proposés |
| Ordre d'apprentissage | Verrouillage implicite proposé | **Recommandation seulement, aucun verrouillage** (section 8) |
| Migration des questions | Décrite sans inventaire | Inventaire vérifié : **57 questions**, toutes à choix unique (section 9) |

---

## 1. Résumé exécutif

L'académie compte **7 parcours, 19 modules et 19 leçons**, tous les 19 leçons étant en statut `EN_ATTENTE_REVUE`. L'architecture est en place (migrations 5 et 6). Le travail restant porte sur le **contenu** :

- Un seul développement complet existe : `s1-structure` (P3, module M3-1). Les autres leçons ne contiennent en général que des objectifs et trois questions.
- Le parcours **P3 (ISO 22000:2018)** est le **pilote qualité** : 8 leçons existantes, relecture à faire en premier.
- Le parcours **P2 (Maîtrise HACCP)** a 2 modules existants. Sa progression complète (équipe HACCP à documentation) n'existe pas encore. Les parties normatives issues du Codex CXC 1-1969 ne seront pas publiées avant réception de cette source.
- Le parcours **P1 (Fondamentaux)** et le parcours **P5 (ISO 22002)** n'ont **aucun module ni aucune leçon**.
- Les parcours **P4**, **P6** et **P7** ont des leçons existantes. Leurs identités et objectifs sont conservés ; leurs modules sont réorganisés et complétés.
- La migration 7 (banque de questions) est préparée mais **non autorisée**.

**Recommandation :** approuver la structure (sections 4 à 6), relire le pilote P3, obtenir les sources bloquantes, puis autoriser la rédaction par lots.

---

## 2. Audit du curriculum actuel (vérifié dans la base et le code)

| Élément | Quantité | Détail |
|---|---|---|
| Parcours | 7 | P1 à P7 (identités ci-dessous, section 4) |
| Modules | 19 | 12 créés en migration 5, 7 créés en migration 6 |
| Leçons | 19 | 12 (migration 5) + 7 ISO (migration 6) ; toutes `EN_ATTENTE_REVUE` |
| Questions | 57 | 3 par leçon ; stockées dans le code Python ; table `learning_questions` vide |
| Type de question | Choix unique | Toutes utilisent un index entier `bonne` ; aucune question à réponses multiples |
| Tentatives (`learning_attempts`) | 0 | Base réelle |
| Évaluations de théorie (`learning_assessments`) | 1 | `s1-structure` : TERMINEE ; historique immuable |

### 2.1 Points solides
- Séquencement, reprise de leçon, navigation précédente / suivante.
- Règle de réussite théorique à **2/3** (`fssc/learning/policy.py`), validée le 2026-12-04. Non modifiée par cette planification.
- Historique immuable (triggers SQLite `RAISE(ABORT)`).
- Sections typées (`OFFICIEL`, `EXPLICATION`, `RECOMMANDATION`, `EXEMPLE`, `A_VERIFIER`) qui séparent normatif, pédagogique et recommandation.

### 2.2 Faiblesses
1. Profondeur inégale : un seul développement complet.
2. Questions hors base : impossible de les réviser ou dater individuellement.
3. Exemples gaufrerie / biscuiterie épars.
4. Références de page non systématiques pour les leçons anciennes.
5. Pas de support bilingue arabe / français.
6. Aucun scénario simulé étiqueté.

---

## 3. Évaluation de la qualité des leçons

Grille (0 à 2 par critère, maximum 10) : C1 objectifs, C2 référence clause et page, C3 développement, C4 évaluation (au moins 3 questions avec explication), C5 statut de vérification.

| Groupe de leçons | Parcours | Score indicatif | Lecture |
|---|---|---|---|
| `s1-structure` | P3 (M3-1) | 9 / 10 | Référence de qualité ; relecture finale |
| `iso-c4` à `iso-c10` (7 leçons) | P3 (M3-2 à M3-8) | 8 / 10 | Structurées ; clauses à confirmer contre le texte source |
| `s2-prp-prpo-ccp`, `s3-haccp` | P2 (M2-1, M2-2) | 5 / 10 | Objectifs et questions ; développement à compléter ; partie Codex bloquée |
| `s4` à `s12` (9 leçons) | P4 (M4-1 à M4-7), P6 (M6-1), P7 (M7-1) | 3 à 5 / 10 | Objectifs et questions seulement |

Les scores sont une appréciation d'audit interne, pas une mesure automatique. Ils doivent être confirmés par relecture humaine.

---

## 4. Les sept parcours, identités conservées

Les identifiants et intitulés ci-dessous sont ceux de la base (`learning_paths`). Ils ne changent pas.

| ID | Intitulé (base) | Équivalent anglais | Rôle dans la progression |
|---|---|---|---|
| P1 | Fondamentaux de la sécurité des denrées | Food Safety Fundamentals | Bases indispensables avant les normes détaillées |
| P2 | Maîtrise HACCP | HACCP Mastery | Méthode HACCP complète |
| P3 | ISO 22000:2018 | ISO 22000:2018 | Pilote qualité ; chapitres 4 à 10 |
| P4 | FSSC 22000 version 7 | FSSC 22000 Version 7 | Exigences additionnelles du référentiel 2.5 |
| P5 | ISO 22002-1:2025 et ISO 22002-100:2025 | ISO 22002-1:2025 and ISO 22002-100:2025 | Exigences PRP par secteur |
| P6 | Management avancé de la sécurité des denrées | Advanced Food Safety Management | Pilotage, performance, changement |
| P7 | Compétences professionnelles en audit | Professional Audit Competencies | Pratique de l'audit et scénarios simulés |

---

## 5. Cartographie : parcours → modules → leçons

**Légende :** **EXISTANT** = présent dans la base et le code. **PROPOSÉ** = ajout ou réorganisation non encore réalisé.

### P1 — Fondamentaux de la sécurité des denrées
| Module | Leçon | Statut | Contenu |
|---|---|---|---|
| — | — | EXISTANT : aucun | Parcours vide |
| M1-1 (PROPOSÉ) | `fund-dangers` (PROPOSÉ) | PROPOSÉ | Dangers biologiques, chimiques et physiques |
| M1-2 (PROPOSÉ) | `fund-allergenes` (PROPOSÉ) | PROPOSÉ | Introduction aux dangers allergènes (exigences détaillées dans `s5`, P4) |
| M1-3 (PROPOSÉ) | `fund-bph-ghp` (PROPOSÉ) | PROPOSÉ — **bloqué : source Codex** | Bonnes pratiques d'hygiène (BPH / GHP) |
| M1-4 (PROPOSÉ) | `fund-gmp` (PROPOSÉ) | PROPOSÉ — **bloqué : source Codex** | Bonnes pratiques de fabrication (GMP) |
| M1-5 (PROPOSÉ) | `fund-prp` (PROPOSÉ) | PROPOSÉ | Notions de PRP ; le détail reste dans M2-1 |
| M1-6 (PROPOSÉ) | `fund-culture` (PROPOSÉ) | PROPOSÉ | Introduction à la culture de sécurité ; l'exigence reste dans `s8` (P4) |
| M1-7 (PROPOSÉ) | `fund-sms` (PROPOSÉ) | PROPOSÉ | Notions de base d'un système de management de la sécurité des denrées |

### P2 — Maîtrise HACCP
| Module | Leçon | Statut | Contenu |
|---|---|---|---|
| M2-1 | `s2-prp-prpo-ccp` | EXISTANT | PRP, PRPo et CCP |
| M2-2 | `s3-haccp` | EXISTANT | Les 7 principes HACCP (vue d'ensemble) |
| M2-3 (PROPOSÉ) | `haccp-equipe` (PROPOSÉ) | PROPOSÉ | Constitution de l'équipe HACCP |
| M2-4 (PROPOSÉ) | `haccp-description-produit` (PROPOSÉ) | PROPOSÉ | Description du produit et usage prévu |
| M2-5 (PROPOSÉ) | `haccp-diagramme` (PROPOSÉ) | PROPOSÉ | Diagramme de fabrication et vérification sur site |
| M2-6 (PROPOSÉ) | `haccp-identification-dangers` (PROPOSÉ) | PROPOSÉ | Identification des dangers |
| M2-7 (PROPOSÉ) | `haccp-analyse-risques` (PROPOSÉ) | PROPOSÉ | Analyse des dangers et évaluation des risques |
| M2-8 (PROPOSÉ) | `haccp-mesures-maitrise` (PROPOSÉ) | PROPOSÉ | Mesures de maîtrise, PRP, PRPo et CCP |
| M2-9 (PROPOSÉ) | `haccp-limites-surveillance` (PROPOSÉ) | PROPOSÉ | Limites critiques, surveillance, actions correctives |
| M2-10 (PROPOSÉ) | `haccp-validation-documentation` (PROPOSÉ) | PROPOSÉ | Validation, vérification et documentation HACCP |

**Note :** les modules M2-3 à M2-10 suivent la progression demandée. Les parties normatives issues du Codex CXC 1-1969 ne sont pas rédigées tant que la source n'est pas disponible.

### P3 — ISO 22000:2018 (pilote)
| Module | Leçon | Statut | Contenu |
|---|---|---|---|
| M3-1 | `s1-structure` | EXISTANT | Vue d'ensemble : chapitres 4 à 10, approche processus (introduction) |
| M3-2 | `iso-c4-contexte` | EXISTANT | Chapitre 4 |
| M3-3 | `iso-c5-leadership` | EXISTANT | Chapitre 5 |
| M3-4 | `iso-c6-planification` | EXISTANT | Chapitre 6 |
| M3-5 | `iso-c7-support` | EXISTANT | Chapitre 7 |
| M3-6 | `iso-c8-realisation` | EXISTANT | Chapitre 8 |
| M3-7 | `iso-c9-evaluation` | EXISTANT | Chapitre 9 |
| M3-8 | `iso-c10-amelioration` | EXISTANT | Chapitre 10 |

Aucun ajout : les 8 leçons existantes sont conservées. Seule la relecture est proposée.

### P4 — FSSC 22000 version 7
| Module | Leçon | Statut | Contenu (clauses 2.5 de la base) |
|---|---|---|---|
| M4-1 | `s4-defense-fraude` | EXISTANT | Défense des aliments et fraude alimentaire (2.5.3, 2.5.4) |
| M4-2 | `s5-allergenes-tracabilite` | EXISTANT | Allergènes, traçabilité et rappel (2.5.6, 2.5.14, 8.3) |
| M4-3 | `s7-fournisseurs-etiquetage` | EXISTANT | Fournisseurs, services, étiquetage (2.5.1, 2.5.2, 2.5.5) |
| M4-4 | `s8-environnement-culture` | EXISTANT | Surveillance environnementale et culture (2.5.7, 2.5.8) |
| M4-5 | `s9-controle-transport` | EXISTANT | Contrôle, transport et entrepôts (2.5.9, 2.5.10) |
| M4-6 | `s10-croisee-verification-liberation` | EXISTANT | Contamination croisée, vérification et libération (2.5.11 à 2.5.13) |
| M4-7 | `s11-equipements-pertes-communication` | EXISTANT | Équipements de mesure, pertes, communication (2.5.15 à 2.5.17) |

**Couverture :** les 21 clauses de la section 2.5 sont rattachées à une leçon existante. Aucun ajout de couverture n'est nécessaire ; seule la qualité des leçons est à améliorer.
**Point de décision :** la leçon `s12-fonction-centrale-audit` (2.5.18) est aujourd'hui rattachée à P7 (voir ci-dessous). Son rattachement à P4 est une option, non appliquée.

### P5 — ISO 22002-1:2025 et ISO 22002-100:2025
| Module | Leçon | Statut | Contenu |
|---|---|---|---|
| — | — | EXISTANT : aucun | Parcours vide |
| M5-1 (PROPOSÉ) | `iso22002-presentation` (PROPOSÉ) | PROPOSÉ | Rôle des deux parties, champ d'application et relation entre elles |
| M5-2 (PROPOSÉ) | `iso22002-batiments` (PROPOSÉ) | PROPOSÉ | Exigences PRP sur les bâtiments et installations (thème à confirmer contre les titres de clauses en base) |
| M5-3 (PROPOSÉ) | `iso22002-equipements` (PROPOSÉ) | PROPOSÉ | Exigences PRP sur les équipements, le transport et les déchets |
| M5-4 (PROPOSÉ) | `iso22002-personnel-hygiene` (PROPOSÉ) | PROPOSÉ | Exigences PRP sur le personnel et l'hygiène |

**Réserve :** l'applicabilité de ces normes à la biscuiterie n'est pas validée. Chaque leçon doit porter une section `A_VERIFIER`.

### P6 — Management avancé de la sécurité des denrées
| Module | Leçon | Statut | Contenu |
|---|---|---|---|
| M6-1 | `s6-actions-revue` | EXISTANT | Actions correctives, audit interne et revue de direction (9.2, 9.3, 10.1) |
| M6-2 (PROPOSÉ) | `adv-analyse-risques-sms` (PROPOSÉ) | PROPOSÉ | Analyse des risques du système (clauses de l'ISO 22000 à identifier) |
| M6-3 (PROPOSÉ) | `adv-gestion-changements` (PROPOSÉ) | PROPOSÉ | Maîtrise des changements |
| M6-4 (PROPOSÉ) | `adv-validation-mesures` (PROPOSÉ) | PROPOSÉ | Validation des mesures de maîtrise |
| M6-5 (PROPOSÉ) | `adv-indicateurs` (PROPOSÉ) | PROPOSÉ | Indicateurs de performance et analyse des tendances |
| M6-6 (PROPOSÉ) | `adv-retrait-rappel` (PROPOSÉ) | PROPOSÉ | Retraits et rappels : pilotage et efficacité (la traçabilité reste dans `s5`) |

### P7 — Compétences professionnelles en audit
| Module | Leçon | Statut | Contenu |
|---|---|---|---|
| M7-1 | `s12-fonction-centrale-audit` | EXISTANT | Fonction centrale et audit interne (2.5.18) |
| M7-2 (PROPOSÉ) | `audit-planification` (PROPOSÉ) | PROPOSÉ | Planification d'un audit (source ISO 19011 à confirmer) |
| M7-3 (PROPOSÉ) | `audit-preuves` (PROPOSÉ) | PROPOSÉ | Preuves objectives et entretien |
| M7-4 (PROPOSÉ) | `audit-constats` (PROPOSÉ) | PROPOSÉ | Rédaction des constats et des non-conformités sans jugement de personne |
| M7-5 (PROPOSÉ) | `audit-actions-correctives` (PROPOSÉ) | PROPOSÉ | Actions correctives et suivi |
| M7-6 (PROPOSÉ) | `audit-scenarios-simules` (PROPOSÉ) | PROPOSÉ | Scénarios pratiques **simulés**, étiquetés comme tels, intégrés à P7 |

### Récapitulatif de la cartographie

| Parcours | Modules existants | Leçons existantes | Modules proposés | Leçons proposées |
|---|---|---|---|---|
| P1 | 0 | 0 | 7 | 7 |
| P2 | 2 | 2 | 8 | 8 |
| P3 | 8 | 8 | 0 | 0 |
| P4 | 7 | 7 | 0 | 0 |
| P5 | 0 | 0 | 4 | 4 |
| P6 | 1 | 1 | 5 | 5 |
| P7 | 1 | 1 | 5 | 5 |
| **Total** | **19** | **19** | **29** | **29** |

Si toutes les propositions sont approuvées, l'académie compte **48 leçons**. Chaque proposition est un module à une leçon ; un regroupement est possible pour réduire le nombre de modules.

---

## 6. Objectifs d'apprentissage par parcours

Objectifs **proposés**, à valider par l'auditeur.

- **P1 :** distinguer dangers biologiques, chimiques, physiques et allergènes ; expliquer le rôle des BPH / GHP, des GMP et des PRP ; décrire les notions de base d'un système de management.
- **P2 :** conduire les étapes préliminaires HACCP (équipe, produit, usage prévu, diagramme) ; analyser et évaluer les dangers ; définir mesures de maîtrise, limites critiques, surveillance, actions correctives et vérification.
- **P3 :** décrire les exigences des chapitres 4 à 10 d'ISO 22000:2018 et les preuves documentées attendues.
- **P4 :** expliquer les exigences additionnelles de la section 2.5 de FSSC 22000 v7 et les relier aux leçons ISO.
- **P5 :** situer ISO/TS 22002-1 et ISO 22002-100, identifier les exigences PRP applicables et signaler ce qui reste à vérifier.
- **P6 :** piloter le système (indicateurs, changements, validation, rappel) et analyser la performance.
- **P7 :** planifier un audit, collecter des preuves objectives, rédiger un constat et proposer une action corrective traçable.

---

## 7. Matrice de disponibilité des sources

| Source | Parcours | Présente dans le projet | Statut |
|---|---|---|---|
| FSSC 22000 v7, section 2.5 (21 clauses, pages 19 à 26) | P4, P7 | Oui (table `clauses`) | Utilisable ; relecture |
| ISO 22000:2018 (42 clauses, pages 21 à 46) | P3, P6, P2 | Oui | Utilisable ; relecture |
| ISO/TS 22002-1:2025 (53 clauses, pages 6 à 13) | P5 | Oui | Applicabilité à valider |
| ISO 22002-100:2025 (53 clauses, pages 9 à 22) | P5 | Oui | Applicabilité à valider |
| Codex CXC 1-1969 (GHP, GMP, annexe HACCP) | P1, P2 | **Non** | **Bloquant** pour les contenus normatifs |
| Règles d'audit FSSC | P7 | **Non** | **Bloquant** pour les contenus de certification |
| ISO 19011 (audit) | P7 | Non confirmé | À vérifier dans `SOURCES_RECOMMANDEES.md` |
| Guides GFSI (culture de sécurité) | P1, P4 | Non confirmé | À vérifier dans `SOURCES_RECOMMANDEES.md` |
| Sources Food Defense / Food Fraud | P4 | Partielle (clauses 2.5.3, 2.5.4 présentes) | Sources officielles complémentaires à identifier |

**Règle :** aucune affirmation normative n'est publiée sur une source marquée « Non » ou « bloquant ».

---

## 8. Progression d'apprentissage

**Séquence recommandée :** P1 → P2 → P3 → P4 → P5 → P6 → P7.

**Règle d'accès : aucun verrouillage.** Chaque parcours, module et leçon reste accessible indépendamment. La séquence est un conseil affiché à l'apprenant, pas une contrainte. Le code actuel n'impose pas de verrouillage et cette version ne propose pas d'en ajouter.

---

## 9. Architecture d'évaluation et migration de la banque de questions

### 9.1 Inventaire préalable (à faire avant toute migration)
- **57 questions** : 36 dans `content.py` (12 leçons × 3) et 21 dans `content_iso22000.py` (7 leçons × 3).
- Chaque question a les champs `q`, `options`, `bonne` (index entier) et `explication`. Aucune question n'a de champ de référence explicite ; la référence est portée par la liste `clauses` de la leçon.
- Toutes les questions sont à choix unique.

### 9.2 Principes de la migration 7 (proposée, non autorisée)
1. **Conserver toutes les questions et réponses** : texte, options, index de la bonne réponse, explication.
2. **Identifiants stables** au format `<id-leçon>-q<n>`, par exemple `s1-structure-q1`. Ils ne changent plus si l'ordre change.
3. **Conserver les références** : la liste de clauses de la leçon est copiée dans la question.
4. **Tester la compatibilité de notation** : pour chacune des 57 questions, `academy.grade(question, bonne)` doit renvoyer vrai, et chaque mauvaise option doit renvoyer faux.
5. **Préserver l'historique** : `learning_assessments` et `learning_attempts` ne sont ni modifiés ni supprimés. Les tentatives existantes portent aujourd'hui un `question_id` égal à la position 1-based ; le mapping vers le nouvel identifiant doit être documenté et testé avant toute écriture. La base réelle ne contient aucune tentative, donc le risque est nul pour l'instant.
6. **Seuil inchangé** : 2/3 (`policy.THEORY_PASS_NUMERATOR` = 2, `THEORY_PASS_DENOMINATOR` = 3). Aucune modification sans approbation explicite.
7. **Sauvegarde** : sauvegarde pré-migration obligatoire, comme pour les migrations précédentes.

### 9.3 Garde-fous
- Ne jamais réécrire une tentative ou une évaluation.
- Ne jamais modifier les règles de compétence ou le seuil sans décision écrite.

---

## 10. Garanties sur le contenu pédagogique

- Une affirmation normative porte une référence (clause et page) provenant de la base. Aucune page ou clause n'est inventée.
- Les sections `OFFICIEL` reproduisent l'exigence ; les sections `EXPLICATION`, `EXEMPLE` et `RECOMMANDATION` sont pédagogiques et doivent être distinguées.
- Les exemples gaufrerie / biscuiterie sont **simulés** et étiquetés comme tels.
- Une leçon porte un statut de vérification (`EN_ATTENTE_REVUE`, `VERIFIEE`, `A_REVOIR`). Le passage à `VERIFIEE` exige une décision humaine consignée.

---

## 11. Estimation des heures (planification)

Estimations de conception, rédaction et relecture. Ce ne sont pas des mesures ; elles doivent être validées.

| Lot | Contenu | Rédaction (h) | Relecture auditeur (h) | Intégration (h) |
|---|---|---|---|---|
| L1 | Relecture des 19 leçons existantes et de leurs 57 questions | 4 | 8 | 3 |
| L2 | P1 : 7 leçons proposées (2 bloquées par Codex) | 14 | 7 | 4 |
| L3 | P2 : 8 leçons proposées (parties normatives bloquées par Codex) | 20 | 10 | 6 |
| L4 | P5 : 4 leçons proposées (applicabilité à valider) | 10 | 6 | 3 |
| L5 | P6 : 5 leçons proposées | 10 | 5 | 3 |
| L6 | P7 : 5 leçons proposées (scénarios simulés inclus) | 10 | 5 | 3 |
| L7 | Migration 7 : banque de 57 questions et tests | 3 | 1 | 4 |
| **Total** | | **71** | **42** | **26** |

Total estimé : **139 heures**, dont **42 heures de relecture humaine obligatoire**.

---

## 12. Classement des priorités

| Rang | Élément | Raison |
|---|---|---|
| 1 | Relecture du pilote P3 (8 leçons) | Sécurise l'existant, sans nouvelle source |
| 2 | Relecture des 57 questions existantes | Prérequis à la migration 7 |
| 3 | Obtenir le Codex CXC 1-1969 | Débloque P1 (GHP / GMP) et P2 |
| 4 | P1 Fondamentaux (sans les parties Codex) | Prérequis pédagogique |
| 5 | P2 Maîtrise HACCP | Parcours le plus utile au métier |
| 6 | Migration 7 (banque de questions) | Statistiques fiables |
| 7 | P6, P7 | Pilotage et pratique de l'audit |
| 8 | P5 ISO 22002 | Applicabilité à valider |

---

## 13. Feuille de route d'implémentation

Chaque étape démarre **uniquement après approbation explicite** de l'utilisateur.

| Étape | Livrable | Condition d'entrée | Condition de sortie |
|---|---|---|---|
| E0 | Approbation de cette version de la structure | Relecture utilisateur | Décision écrite |
| E1 | Relecture du pilote P3 et des 57 questions | E0 | Statuts mis à jour après décision humaine |
| E2 | Fourniture des sources bloquantes | Sources accessibles à l'utilisateur | Sources marquées « Oui » |
| E3 | Migration 7 (inventaire, IDs, tests de notation) | E1 | Tests de notation et d'immuabilité verts |
| E4 | P1 puis P2 (parties non bloquées) | E2 et E3 | Leçons relues |
| E5 | P6, P7, puis P5 | E4 | P5 seulement après validation d'applicabilité |
| E6 | Revue globale ; mise à jour de `PROJECT_STATUS.md` | E5 | Suite de tests verte |

Aucune étape n'est commitée sans demande explicite.

---

## 14. Risques

| Risque | Impact | Probabilité | Mesure |
|---|---|---|---|
| Contenu normatif faux publié | Élevé | Moyenne | `EN_ATTENTE_REVUE` par défaut ; relecture obligatoire |
| Codex CXC 1-1969 non disponible | Élevé | Élevée | P1 (GHP/GMP) et P2 (parties normatives) suspendus |
| Modification de l'historique | Élevé | Faible | Triggers d'immuabilité ; tests dédiés |
| Migration 7 casse la notation | Élevé | Moyenne | Test de chacune des 57 questions avant écriture |
| Cas d'usine fabriqués | Élevé | Faible | Scénarios étiquetés « simulé » |
| Dépassement du budget IA (10 USD/mois) | Moyen | Moyenne | Pas de génération IA en masse sans approbation |
| Applicabilité ISO 22002 mal comprise | Moyen | Moyenne | Section `A_VERIFIER` obligatoire |
| Clé API exposée dans le chat | Élevé | Moyenne | Rotation recommandée ; clé uniquement en variable d'environnement |

---

## Décisions ouvertes pour l'utilisateur

1. Approuver la structure des parcours P1 à P7 et la cartographie (sections 4 et 5).
2. Décider si `s12-fonction-centrale-audit` (2.5.18) reste en P7 ou passe en P4.
3. Fournir le Codex CXC 1-1969 et les règles d'audit FSSC.
4. Confirmer l'applicabilité d'ISO 22002 à la biscuiterie, ou la faire valider par un auditeur.
5. Décider s'il faut faire tourner la clé API partagée précédemment dans le chat.
6. Décider si les cinq documents de contrat indexés doivent rester dans la base avant toute copie externe.
7. Autoriser ou non les étapes de rédaction (E1 et suivantes). **Aucune implémentation sans cette autorisation.**
