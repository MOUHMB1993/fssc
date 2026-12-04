# Revue pilote P3 — ISO 22000:2018 (huit leçons)

> **Statut :** revue technique par un assistant, à confirmer par un auditeur. Aucune leçon n'est passée à `VERIFIEE` ; la décision reste humaine.
>
> **Date :** 2026-12-04. **Référentiel de comparaison :** `ISO 22000 v 2018 Fr.pdf` (dossier de veille réglementaire, 13-ISO 22000) et la table `clauses` de la base (42 lignes).

## 1. Ce qui a été vérifié

| Contrôle | Méthode | Résultat |
|---|---|---|
| Numéros et titres des clauses (4 à 10 et sous-clauses) | Comparaison de la table `clauses` avec le titre imprimé dans le PDF | 42 / 42 titres trouvés |
| Pages enregistrées | Page du PDF où le titre apparaît | 42 / 42 pages identiques aux pages enregistrées |
| Pages des chapitres dans `sections.py` (ISO22000_CHAPTERS) | Comparaison avec la table `clauses` | Identiques (4 : 21 ; 5 : 22 ; 6 : 24 ; 7 : 25 ; 8 : 30 ; 9 : 43 ; 10 : 46) |
| Numéros cités dans les questions et explications | Comparaison avec la table `clauses` | Tous existants ; intitulés cités conformes |
| Sous-clauses signalées « à relire » (9.1.1, 9.1.2, 9.3.1 à 9.3.3) | Existence et titre | Présentes et titrées |

## 2. Ce qui n'a pas été vérifié

- Le **texte** des exigences (formulations « doit », listes a), b), c)…) n'a pas été comparé mot à mot aux leçons. Les leçons ne reproduisent pas le texte normatif, mais leurs explications doivent être relues sur ce point.
- La correspondance PDCA (chapitres 4–6 : planifier, 7–8 : faire, 9 : vérifier, 10 : agir) est une aide pédagogique. Elle est signalée comme telle dans la leçon `s1-structure`.

## 3. Anomalie relevée

| Leçon | Question | Problème | Proposition |
|---|---|---|---|
| `iso-c10-amelioration` | « Quel sous-chapitre traite de la non-conformité et des actions correctives ? » | L'option **8.9** (« Maîtrise des non-conformités des produits et des processus ») est un distracteur trop proche de la bonne réponse 10.1. Un apprenant peut hésiter à juste titre. | Remplacer 8.9 par **7.5** (« Informations documentées ») et conserver la bonne réponse 10.1 (index 1). |

**Correction appliquée** (décision de l'utilisateur : « Yes, fix 8.9 ») :

- contenu Python : `fssc/learning/content_iso22000.py`, option 8.9 remplacée par 7.5 ;
- base : migration 10 (`académie : correction d'un distracteur ISO 22000 (chapitre 10)`), qui ne modifie que la ligne `iso-c10-amelioration-q1` si elle contient encore l'ancien texte, et qui accepte une base neuve déjà corrigée par la migration 8 ;
- la base locale est passée en version 10 après une sauvegarde `fssc_pre_migration_v10_*.db` ;
- les tentatives et évaluations ne sont pas modifiées.

## 4. Points à relire par un auditeur avant `VERIFIEE`

1. Formulations des questions et des explications, en particulier `s1-structure` (PDCA et « faire = chapitres 7 et 8 »).
2. Exemples fictifs de chaque leçon : cohérence avec les exigences réelles de la clause.
3. Leçons `iso-c8-realisation` et `iso-c9-evaluation` : exigences détaillées des sous-clauses 8.x et 9.x, dont la liste est longue.
4. Distinction « exigence » / « recommandation » dans chaque bloc `RECOMMANDATION`.

## 5. Conclusion

Les références de P3 (numéros, titres, pages) sont **exactes** pour les huit leçons. Une anomalie de distracteur est à corriger après décision. Les leçons peuvent passer à `VERIFIEE` après relecture humaine des points 4.1 à 4.4 ci-dessus.
