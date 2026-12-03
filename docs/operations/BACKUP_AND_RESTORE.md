# Sauvegarde et restauration

Dernière mise à jour : 2026-12-03 (phase 0b).

## Ce qui est sauvegardé

Uniquement la base `data/fssc.db`, par la méthode de sauvegarde de SQLite (cohérente même si l'application est ouverte). Les fichiers de `data/converted/` ne sont **pas** sauvegardés par ce système : ce sont des copies régénérables, et les contrats y sont exclus volontairement (voir [GIT_AND_CONFIDENTIALITY.md](GIT_AND_CONFIDENTIALITY.md)).

## Où sont les sauvegardes

| Dossier | Contenu | Rotation |
|---|---|---|
| `backups/daily/` | `fssc_daily_AAAA-MM-JJ.db`, une par jour | 10 dernières conservées |
| `backups/pre_migration/` | `fssc_pre_migration_vN_AAAAMMJJ_HHMMSS_micro.db`, avant chaque migration | jamais supprimées automatiquement |
| `backups/pre_restore/` | `fssc_pre_restore_AAAAMMJJ_HHMMSS.db`, avant chaque restauration | jamais supprimées automatiquement |

Les trois dossiers sont exclus de Git. Chaque fichier pèse environ 81 Mo : 10 copies quotidiennes occupent donc près de 800 Mo.

## Quand une sauvegarde est créée

- **Quotidienne** : au premier démarrage de l'application de la journée (`run.bat`), une seule fois par jour civil. Les rechargements de page ne créent pas de copie : le démarrage est mémorisé pour la durée du processus, et un fichier du jour bloque toute nouvelle copie.
- **Avant migration** : obligatoire. Si la sauvegarde échoue, la migration n'est pas lancée.
- **Manuelle** : `python -m fssc.core backup` (crée la copie du jour si elle n'existe pas encore).

## Sécurité des copies

1. La copie est écrite dans un fichier temporaire `.tmp`.
2. `PRAGMA integrity_check` doit renvoyer `ok`.
3. Seulement alors, le fichier reçoit son nom définitif.

Une copie qui échoue ne laisse aucun fichier définitif. La base active n'est jamais supprimée ni modifiée par une sauvegarde.

## Cas d'erreur

| Situation | Comportement |
|---|---|
| Espace disque insuffisant (il faut environ 2 fois la taille de la base + 50 Mo) | Sauvegarde quotidienne abandonnée, message dans `logs/backup.log`, l'application continue |
| Base verrouillée | Idem, délai de 15 secondes puis abandon |
| Droits d'accès refusés | Idem, l'erreur est consignée |
| Migration bloquée par une sauvegarde préalable échouée | Migration annulée, l'application affiche le message |

Le journal est `logs/backup.log`.

## Restauration

La restauration n'est **jamais automatique**. Elle exige une commande explicite avec `--confirmer` :

```powershell
python -m fssc.core restore "backups\daily\fssc_daily_2026-12-01.db" --confirmer
```

Étapes effectuées :

1. Contrôle d'intégrité de la sauvegarde choisie, et présence des tables `documents`, `passages`, `clauses`.
2. Copie de sécurité de la base actuelle dans `backups/pre_restore/`.
3. Copie de la sauvegarde vers un fichier temporaire à côté de la base, nouveau contrôle.
4. Remplacement de la base active par ce fichier vérifié.
5. Contrôle d'intégrité de la base restaurée.

Si une étape échoue avant l'étape 4, la base active reste intacte. Si Windows refuse le remplacement (fichier ouvert), fermez l'application (`run.bat`) puis relancez la commande.

**Procédure de reprise après incident :**
1. Fermer l'application.
2. Lister les sauvegardes : `python -m fssc.core status`.
3. Restaurer la plus récente saine avec la commande ci-dessus.
4. Relancer l'application et vérifier le tableau de bord (les chiffres doivent correspondre à la sauvegarde).

## Limites connues

- Les sauvegardes sont sur le même disque que la base. Elles protègent contre une erreur ou une corruption, pas contre la perte du disque. Une copie externe régulière reste nécessaire.
- Pas de sauvegarde des fichiers source (dossier SOBCO, en lecture seule) ni de `data/converted/`.
- Aucune sauvegarde chiffrée.
- La restauration remplace toute la base : elle ne restaure pas une partie des données.
