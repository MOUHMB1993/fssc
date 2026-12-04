# Revue du parcours P4 — FSSC 22000 version 7

Statut : **corrections appliquées** (contenu `fssc/learning/content.py` et migration 11). Non committé.
Date : 2026-12-04.

Points restant ouverts après correction :
- deux références ISO citées sans page vérifiée : `s5` Q2 (ISO 22000 8.3) et `s9` Q3 (ISO 22000 8.7) — à contrôler dans la table `clauses` ;
- ISO 22002-100:2025 (16.2 et 16.3) toujours absente du projet ;
- `s12` : rattachée à P4 (module M4-8) par la migration 15 ; décision prise par l'utilisateur. Attention : 2.5.18 ne s'applique qu'aux sous-catégories BIII, E, F et G (multi-sites), pas à la biscuiterie CIV ;
- relecture auditeur avant tout passage à `VERIFIEE`.

## 1. Source de référence

- Document : `referentiels/FSSC-v7/FSSC-22000-Scheme-Version-7.pdf`, FSSC 22000 Version 7.0, mai 2026 (la plus récente disponible dans le projet).
- Section 2.5 « FSSC 22000 Additional Requirements », pages PDF 19 à 26.
- Convention de pages : **numéro de page PDF**, comme dans la table `clauses`. La page imprimée est la page PDF moins 1.
- Texte vérifié clause par clause dans l'extraction du PDF. Les titres et les pages de la table `clauses` correspondent au texte.

## 2. Périmètre P4 et écart avec le plan

Le plan de curriculum place sept leçons existantes dans P4 : `s4`, `s5`, `s7`, `s8`, `s9`, `s10`, `s11` (modules M4-1 à M4-7). La leçon `s12` (2.5.18, fonction centrale) reste rattachée à P7 : c'est la décision ouverte n° 2 du plan.

**Écart relevé :** le plan dit « 21 clauses ». La section 2.5 contient 20 numéros de clause (2.5.1 à 2.5.18, avec 2.5.18.1 et 2.5.18.2). La table `clauses` compte 21 lignes parce qu'elle inclut l'en-tête « 2.5 ». Le plan doit être corrigé sur ce point.

## 3. Synthèse

| Constat | Gravité |
|---|---|
| 4 leçons sur 7 citent une clause ou un point qui n'est pas celui de la clause indiquée (`s10`, `s11`, `s9`, `s8`). | Élevée |
| `s7` : le logo est présenté sans l'interdiction d'usage sur produit, étiquette, emballage et certificats d'analyse (2.5.5 c). | Élevée |
| `s8` : la surveillance environnementale ne mentionne pas son champ d'application (BIII, C, I, K). | Moyenne |
| `s9` : la question sur le transport parle de température et de séparation ; la clause 2.5.10 parle de FEFO et de nettoyage des citernes. | Élevée |
| Aucune leçon ne traite de 2.5.13 (conception et développement de produit), bien que la leçon `s10` la liste. | Moyenne |
| Plusieurs explications ne s'appuient sur aucun texte de la v7 (ex. `s8` Q3, `s9` Q3, `s5` Q3). | Élevée |
| Certaines questions portent sur un fonctionnement de l'outil (« Matrice », statut « CLOS CONFIRMÉ »), pas sur une exigence. Elles doivent être classées comme procédure interne. | Moyenne |

## 4. Revue par leçon

### M4-1 — `s4-defense-fraude` — clauses 2.5.3 et 2.5.4 (p. 20)

**Texte v7 :**
- 2.5.3 a) : évaluation de la menace et plan de défense élaborés et tenus à jour par du personnel compétent ; b) plan mis en œuvre, conforme à la législation, à jour ; c) pour FII, plans de défense des fournisseurs.
- 2.5.4 a) à c) : même logique pour la vulnérabilité à la fraude et le plan d'atténuation.
- Les définitions détaillées sont dans ISO 22002-100:2025, clauses 16.2 et 16.3. **Ce document n'est pas dans les sources du projet** : il ne peut pas être cité avec une page.

**Problèmes :**
- Q1 et Q2 donnent des définitions (menace intentionnelle, fraude pour gain économique) qui ne sont pas dans le texte de la v7. Elles sont correctes mais non sourcées.
- Q3 renvoie à la page « Matrice » : c'est une procédure interne, pas une exigence.

**Proposition :** garder le thème, remplacer les questions par des questions sur les obligations 2.5.3 a) à c) et 2.5.4 a) à c). Citer « 2.5.3 (p. 20) » et « 2.5.4 (p. 20) ». Signaler ISO 22002-100 comme source manquante.

### M4-2 — `s5-allergenes-tracabilite` — clauses 2.5.6 (p. 21), 2.5.14 (p. 24), 8.3

**Texte v7, 2.5.6 :** plan de gestion des allergènes avec a) liste des allergènes, b) analyse de risque de contamination croisée, c) mesures de maîtrise, d) validation et vérification (tests selon le risque), e) étiquettes de mise en garde seulement si le risque subsiste après maîtrise, f) formation, g) **revue au moins annuelle** et après incident.

**Texte v7, 2.5.14 :** traçabilité des parties comestibles de la carcasse, **pour la sous-catégorie C0 uniquement**.

**Problèmes :**
- Q1 est juste mais ne couvre que a) à c). Le délai de revue annuel (g) et les étiquettes de mise en garde (e) ne sont pas traités.
- La leçon affiche 2.5.14 sans préciser qu'elle ne vaut que pour C0.
- Q2 (traçabilité) s'appuie sur la clause 8.3 de l'ISO 22000, pas sur la v7 : c'est acceptable si la référence ISO est citée.
- Q3 (rappel) : aucune clause 2.5 ne définit le rappel. La clause la plus proche est 2.5.17 b) : information de l'organisme de certification dans les 3 jours ouvrés pour un rappel public.

**Proposition :** ajouter la règle de revue annuelle et la limite des étiquettes de mise en garde. Préciser le champ C0 pour 2.5.14. Remplacer Q3 par la règle des 3 jours ouvrés (2.5.17 b).

### M4-3 — `s7-fournisseurs-etiquetage` — clauses 2.5.1 (p. 19), 2.5.2 (p. 19), 2.5.5 (p. 20)

**Texte v7, 2.5.1 :** a) laboratoires compétents (ISO/IEC 17025) pour les analyses critiques ; b) procédure d'achat en urgence ; c) politique sur les substances interdites pour C0, CI, CIII, CIV ; d) revue des spécifications de matières premières et de produits finis.

**Texte v7, 2.5.2 :** a) étiquetage conforme à la réglementation du pays de vente, allergènes compris ; b) produit non étiqueté : information disponible ; c) toute allégation doit être validée et tracée (bilan de masse) ; d) gestion des artworks et des impressions.

**Texte v7, 2.5.5 :** a) logo réservé au marketing ; b) copie du logo fournie par l'organisme de certification, couleurs précisées ; c) **interdiction** d'utiliser le logo, ou une mention de certification, sur le produit, l'étiquetage, l'emballage, les certificats d'analyse (CoA/CoC), ou tout moyen laissant croire que FSSC approuve le produit.

**Problèmes :**
- Q1 (« maîtrise des services et matières achetées ») est générique. Les points précis de 2.5.1 ne sont pas enseignés.
- Q3 (logo) dit seulement « suit les règles de l'organisme de certification ». L'interdiction sur le produit et l'emballage, qui est l'exigence la plus contrôlée en audit, n'apparaît pas.

**Proposition :** remplacer Q1 par une question sur 2.5.1 b) ou c). Reformuler Q3 autour de 2.5.5 c). Citer les pages 19 et 20.

### M4-4 — `s8-environnement-culture` — clauses 2.5.7 (p. 21), 2.5.8 (p. 22)

**Texte v7, 2.5.7 :** applicable aux sous-catégories **BIII, C, I et K** uniquement. Programme de surveillance environnementale basé sur le risque ; évaluation de l'efficacité des contrôles ; données et analyse de tendance ; revue au moins annuelle, et avant si : changement significatif, absence prolongée de positifs, tendance de résultats hors spécification, détection répétée de pathogènes, alerte ou rappel.

**Texte v7, 2.5.8 :** a) la direction établit un objectif de culture de sécurité et fournit les ressources, avec au minimum communication, formation, retour et engagement des employés, mesure de performance ; b) plan documenté avec cibles et échéances, revu en revue de direction ; c) engagement démontrable de tout le personnel.

**Problèmes :**
- Le champ d'application de 2.5.7 n'est pas indiqué.
- Q3 (« analyse, action corrective et vérification ») est une bonne pratique générale. Elle n'est pas le texte de 2.5.7, qui énumère des déclencheurs de revue du programme. L'explication affirme une exigence que le texte ne contient pas.
- Q2 : la leçon ne cite pas les quatre éléments minimums de 2.5.8 a).

**Proposition :** ajouter le champ BIII, C, I, K. Remplacer Q3 par les déclencheurs de 2.5.7 d). Compléter Q2 avec les éléments de 2.5.8 a).

### M4-5 — `s9-controle-transport` — clauses 2.5.9 (p. 22), 2.5.10 (p. 23)

**Texte v7, 2.5.9 :** a) politique et objectifs qualité, paramètres qualité alignés sur les spécifications, analyse des résultats pour la revue de direction, audit interne qualité ; b) contrôle des quantités (unité, poids, volume) et **étalonnage** des équipements de qualité ; c) procédures de démarrage et de changement de série, avec retrait de l'étiquetage précédent.

**Texte v7, 2.5.10 :** a) procédure de gestion des stocks avec **rotation FEFO combinée au FIFO** ; b) pour C0, conditions post-abattage ; c) citernes : plan de nettoyage fondé sur le risque, validation du nettoyage, accord fournisseur pour les citernes reçues.

**Problèmes :**
- Q2 (« température, propreté, séparation ») ne correspond à aucune clause 2.5.10. La rotation FEFO/FIFO et le nettoyage des citernes sont les exigences réelles.
- Q3 (« produit non conforme isolé ») ne vient pas de 2.5.9 ni de 2.5.10. C'est une exigence ISO 22000 (clause 8.7) : à citer comme telle ou à retirer.
- Q1 : la leçon ne mentionne pas l'étalonnage de 2.5.9 b), qui est pourtant la réponse à la question « quel contrôle des instruments ? » posée dans `s11`.

**Proposition :** remplacer Q2 par une question FEFO/FIFO (2.5.10 a). Citer ISO 22000 8.7 pour Q3 ou remplacer la question. Ajouter l'étalonnage de 2.5.9 b).

### M4-6 — `s10-croisee-verification-liberation` — clauses 2.5.11 (p. 22), 2.5.12 (p. 23), 2.5.13 (p. 23)

**Texte v7, 2.5.11 :** a) packaging à effet fonctionnel (BIII, C, I) ; b) C0 : inspection à l'abattoir ; c) D : ingrédients à effet sur la santé animale ; d) **corps étrangers** : évaluation du risque pour détecteurs, procédure, gestion des casses.

**Texte v7, 2.5.12 :** contrôles de site et vérifications des PRP **au moins mensuels**, fréquence et critères d'échantillonnage fondés sur le risque.

**Texte v7, 2.5.13 :** procédure de conception et développement de produit : impact sur le SMSDA, nouveaux dangers, formation, équipements, essais de production et de durée de conservation, validation des instructions de cuisson.

**Problèmes :**
- Le titre « libération » n'est pas dans 2.5.11 ni 2.5.13. La libération de produit est dans 2.5.9 a) ii. Q3 cite donc la mauvaise clause.
- Q1 (contamination croisée) est générique. 2.5.11 traite surtout des corps étrangers (d).
- Q2 (PRP) omet la fréquence mensuelle et la base risque de 2.5.12.
- **2.5.13 n'est enseignée nulle part** alors qu'elle figure dans les clauses de la leçon.

**Proposition :** réécrire le titre (« Contrôles des corps étrangers, vérification des PRP et conception de produit »). Ajouter une question sur 2.5.13. Citer 2.5.9 a) ii pour la libération.

### M4-7 — `s11-equipements-pertes-communication` — clauses 2.5.15 (p. 24), 2.5.16 (p. 24), 2.5.17 (p. 24)

**Texte v7, 2.5.15 :** a) spécification d'achat pour les équipements (conception hygiénique, usage, produits), preuve fournisseur avant installation ; b) gestion du changement fondée sur le risque, mise en service documentée.

**Texte v7, 2.5.16 :** a) politique et objectifs mesurables de réduction des pertes avec échéances ; b) dons contrôlés ; c) surplus et sous-produits destinés à l'alimentation animale maîtrisés ; d) conformité légale.

**Texte v7, 2.5.17 :** informer l'organisme de certification **sous 3 jours ouvrés** : a) événements graves touchant le SMSDA ou la certification ; b) rappels publics, mesures réglementaires, procédures judiciaires, fraudes.

**Problèmes :**
- **Q1 est fausse pour 2.5.15** : l'étalonnage n'est pas dans 2.5.15. Il relève de 2.5.9 b) et de l'ISO 22000 7.1.5. La leçon se trompe de clause.
- Q2 (pertes) est acceptable mais ne reprend pas la politique avec objectifs mesurables (a).
- Q3 (« parties prenantes, dont l'organisme certificateur ») est trop vague : la v7 fixe un délai de 3 jours ouvrés.

**Proposition :** remplacer Q1 par une question sur 2.5.15 a) (spécification d'achat avant installation). Remplacer Q3 par la règle des 3 jours ouvrés (2.5.17). Compléter Q2 avec 2.5.16 a).

## 5. Hors périmètre P4

- **`s12-fonction-centrale-audit` — 2.5.18 (p. 26)** : reste en P7 selon le plan. Ce texte est exact (formation de 40 h pour l'auditeur principal, 16 h pour les autres, 8 h de formation FSSC, audit annuel). Décision à prendre : P7 ou P4 (décision n° 2 du plan).

## 6. Sources manquantes et points à trancher

1. **ISO 22002-100:2025** (clauses 16.2 et 16.3 pour défense et fraude) n'est pas dans le projet. Les questions sur ces points ne peuvent pas être citées avec une page.
2. **ISO 22000:2018 clauses 7.1.5, 8.3 et 8.7** sont citées par des leçons ou des corrections proposées. Les pages doivent être vérifiées dans la table `clauses` avant toute citation.
3. **Décision :** `s12` reste en P7 ou passe en P4.
4. **Décision :** les questions « Matrice » et « CLOS CONFIRMÉ » (procédure de l'outil) doivent-elles être gardées dans P4, ou déplacées vers une section « procédure interne » ?
5. **Relecture humaine** : comme pour P1, P2 et P3, aucune leçon P4 ne passe à `VERIFIEE` sans relecture d'un auditeur.

## 7. Plan de correction proposé (après accord)

1. Réécrire les objectifs et les explications des sept leçons avec clause et page PDF.
2. Conserver le **nombre** de questions et la **position** de la bonne réponse quand c'est possible, pour préserver l'historique des tentatives (`learning_attempts` stocke la position de réponse).
3. Si une bonne réponse change de position, le faire par une migration explicite, comme la migration 10 pour P3.
4. Tests : ajuster les tests de référence P4, puis lancer la suite complète.
