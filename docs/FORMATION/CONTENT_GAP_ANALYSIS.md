# Analyse des écarts de contenu — Académie FSSC Assistant (version 2, corrigée)

> **Planification uniquement.** Aucune modification de code, de base de données ou de migration. Contenu non validé : relecture humaine requise.

**Date de référence :** 2026-12-04
**Référence :** [CURRICULUM_MASTER_PLAN.md](CURRICULUM_MASTER_PLAN.md) (version 2)

## Légende

| Statut | Signification |
|---|---|
| **EXISTANT** | Présent dans la base et le code ; développement variable |
| **À AMÉLIORER** | Présent mais incomplet (objectifs et questions seulement) |
| **EN ATTENTE DE VÉRIFICATION** | Structuré, mais pas encore relu par un auditeur |
| **PROPOSÉ** | Ajout non encore réalisé |
| **BLOQUÉ** | Ne peut pas être rédigé avant réception d'une source |

## 1. Écarts par parcours

### P1 — Fondamentaux de la sécurité des denrées
| Sujet | Statut | Écart | Action proposée |
|---|---|---|---|
| Parcours entier | **PROPOSÉ** (aucun existant) | 0 module, 0 leçon | 7 leçons (M1-1 à M1-7) |
| Dangers biologiques, chimiques, physiques | PROPOSÉ | Aucune leçon | Créer `fund-dangers` |
| Dangers allergènes (introduction) | PROPOSÉ | Les exigences sont dans `s5` (P4) | Créer `fund-allergenes` sans dupliquer `s5` |
| BPH / GHP | **BLOQUÉ** | Source Codex absente | Attendre le Codex CXC 1-1969 |
| GMP | **BLOQUÉ** | Source Codex absente | Attendre le Codex CXC 1-1969 |
| Notions de PRP | PROPOSÉ | Le détail est dans `s2` (P2) | Introduction seulement |
| Culture de sécurité (introduction) | PROPOSÉ | L'exigence est dans `s8` (P4) | Introduction seulement |
| Notions de SMS | PROPOSÉ | Aucune leçon | Créer `fund-sms` |

### P2 — Maîtrise HACCP
| Sujet | Statut | Écart | Action proposée |
|---|---|---|---|
| PRP, PRPo, CCP | EXISTANT (`s2`) + À AMÉLIORER | Développement à compléter | Relire et compléter |
| Les 7 principes (vue d'ensemble) | EXISTANT (`s3`) + À AMÉLIORER | Pas de détail par étape | Relire ; partie Codex **BLOQUÉE** |
| Équipe HACCP | PROPOSÉ | Absent | Créer M2-3 |
| Description du produit, usage prévu | PROPOSÉ | Absent | Créer M2-4 |
| Diagramme de fabrication | PROPOSÉ | Absent | Créer M2-5 |
| Identification des dangers | PROPOSÉ | Absent | Créer M2-6 |
| Analyse et évaluation des risques | PROPOSÉ | Absent | Créer M2-7 |
| Mesures de maîtrise, PRP, PRPo, CCP | PROPOSÉ | Partiellement dans `s2` | Créer M2-8 |
| Limites critiques, surveillance, actions correctives | PROPOSÉ | Absent | Créer M2-9 |
| Validation, vérification, documentation | PROPOSÉ | Absent | Créer M2-10 |
| Parties normatives Codex | **BLOQUÉ** | Source absente | Ne pas publier |

### P3 — ISO 22000:2018 (pilote)
| Sujet | Statut | Écart | Action proposée |
|---|---|---|---|
| M3-1 vue d'ensemble (`s1-structure`) | EXISTANT ; **VÉRIFICATION** | Référence de qualité | Relecture finale |
| M3-2 à M3-8 (`iso-c4` à `iso-c10`) | EXISTANT ; **EN ATTENTE DE VÉRIFICATION** | Clauses à confirmer contre le texte source | Relecture clause par clause (lot L1) |
| Doublons | Aucun | — | Conserver les 8 leçons sans ajout |

### P4 — FSSC 22000 version 7
| Sujet | Statut | Écart | Action proposée |
|---|---|---|---|
| Clauses 2.5 (21 clauses) | EXISTANT (7 leçons, M4-1 à M4-7) | Toutes couvertes ; qualité à améliorer | Relire les 7 leçons |
| Défense et fraude (2.5.3, 2.5.4) | EXISTANT (`s4`) | Reste dans P4 (correction validée) | Relire |
| `s12-fonction-centrale-audit` (2.5.18) | EXISTANT, rattaché à P7 | Choix de rattachement à trancher | Décision utilisateur : P7 ou P4 |

### P5 — ISO 22002-1:2025 et ISO 22002-100:2025
| Sujet | Statut | Écart | Action proposée |
|---|---|---|---|
| Parcours entier | **PROPOSÉ** (aucun existant) | 0 module, 0 leçon | 4 leçons (M5-1 à M5-4) |
| Présentation et relation des deux parties | PROPOSÉ | Absent | Créer M5-1 |
| Exigences PRP : bâtiments, équipements, personnel | PROPOSÉ | Absent ; thèmes à confirmer contre les titres de clauses en base | Créer M5-2 à M5-4 |
| Applicabilité à la biscuiterie | **À VÉRIFIER** | Non validée | Décision d'auditeur ; section `A_VERIFIER` obligatoire |

### P6 — Management avancé de la sécurité des denrées
| Sujet | Statut | Écart | Action proposée |
|---|---|---|---|
| Actions correctives, audit interne, revue (`s6`) | EXISTANT ; À AMÉLIORER | Objectifs et questions | Relire et compléter |
| Analyse des risques du système | PROPOSÉ | Absent | Créer M6-2 |
| Maîtrise des changements | PROPOSÉ | Absent | Créer M6-3 |
| Validation des mesures de maîtrise | PROPOSÉ | Absent | Créer M6-4 |
| Indicateurs de performance | PROPOSÉ | Absent | Créer M6-5 |
| Retraits et rappels (pilotage) | PROPOSÉ | Traçabilité dans `s5` | Créer M6-6 |

### P7 — Compétences professionnelles en audit
| Sujet | Statut | Écart | Action proposée |
|---|---|---|---|
| Fonction centrale et audit interne (`s12`) | EXISTANT ; À AMÉLIORER | Objectifs et questions | Relire et compléter |
| Planification d'audit | PROPOSÉ | Source ISO 19011 non confirmée | Créer M7-2 après vérification de la source |
| Preuves objectives et entretien | PROPOSÉ | Absent | Créer M7-3 |
| Constats et non-conformités | PROPOSÉ | Absent | Créer M7-4 |
| Actions correctives et suivi | PROPOSÉ | Absent | Créer M7-5 |
| Scénarios pratiques simulés | PROPOSÉ | Absents ; intégrés à P7 | Créer M7-6, étiqueté « simulé » |
| Règles d'audit FSSC | **BLOQUÉ** | Source absente | Attendre la source |

## 2. Écarts par type de contenu

| Type | État actuel | Écart |
|---|---|---|
| Objectifs | Présents pour les 19 leçons | Relecture de cohérence |
| Questions | 57 dans le code Python, toutes à choix unique | Pas de table `learning_questions` remplie ; pas d'identifiant stable ; migration 7 non autorisée |
| Explications | Présentes pour les 57 questions | Vérifier les références |
| Développement | Un seul développement complet (`s1-structure`) | 18 leçons à développer ou compléter |
| Exemples gaufrerie / biscuiterie | Épars | Systématiser, étiquetés « simulé » |
| Références clause et page | Présentes pour P3 et `s1` | Vérifier les autres leçons |
| Arabe / français | Absent | Non prévu dans ce lot ; décision à prendre |

## 3. Synthèse chiffrée

| Indicateur | Actuel (vérifié) | Cible si tout est approuvé |
|---|---|---|
| Parcours | 7 | 7 (identités inchangées) |
| Parcours sans module | 2 (P1, P5) | 0 |
| Modules | 19 | 48 |
| Leçons | 19 | 48 |
| Leçons en `EN_ATTENTE_REVUE` | 19 | Diminue au fil des relectures |
| Leçons `VERIFIEE` | 0 | Décision humaine par leçon |
| Questions | 57 | Migrées avec identifiants stables (migration 7, non autorisée) |

## 4. Sujets bloqués par une source

| Sujet | Bloqué par | Débloqué par |
|---|---|---|
| BPH / GHP, GMP (P1) | Codex CXC 1-1969 absent | Fourniture de la source |
| Parties normatives HACCP (P2) | Codex CXC 1-1969 absent | Fourniture de la source |
| Règles de certification et audit (P7) | Documents FSSC absents | Fourniture de la source |
| Applicabilité ISO 22002 (P5) | Décision d'auditeur | Confirmation écrite |

## 5. Ce qui ne doit pas être fait sans approbation

- Modifier le code, la base de données ou les migrations.
- Générer des leçons ou des questions.
- Modifier les règles de compétence ou le seuil 2/3.
- Modifier ou supprimer l'historique des évaluations ou des tentatives.
- Publier une affirmation normative sur une source bloquée.
- Déplacer un parcours ou changer son identifiant.
- Passer une leçon à `VERIFIEE` sans décision humaine consignée.

## 6. Prochaine étape

Après approbation de la structure : E1, relecture du pilote P3 et des 57 questions. Cette étape ne nécessite aucune nouvelle source.
