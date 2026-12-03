# Migrations de la base de données

Dernière mise à jour : 2026-12-03 (phase 0b).

## Principe

- La version du schéma est stockée dans `PRAGMA user_version` de `data/fssc.db`.
- Chaque migration porte un numéro (1, 2, 3...). Elle ne s'exécute qu'une fois.
- Chaque migration s'exécute dans une transaction : en cas d'erreur, tout est annulé et la version ne change pas.
- Chaque tentative est consignée dans la table `schema_migrations` (statut `running`, `ok` ou `failed`, avec le message d'erreur).
- Une tentative restée `running` (arrêt brutal pendant la migration) bloque toute nouvelle migration jusqu'à vérification.
- Une sauvegarde de pré-migration est créée avant chaque migration (voir [BACKUP_AND_RESTORE.md](BACKUP_AND_RESTORE.md)).

## Où sont les migrations

Dans `fssc/core/migrations.py`, dans la liste `MIGRATIONS`. Chaque entrée contient : numéro, nom, fonction d'application.

## Migrations existantes

| Version | Nom | Effet |
|---|---|---|
| 1 | audit_log et second_confirme_le | Crée la table `audit_log` si absente. Ajoute `second_confirme_le` à `evidence_links` si absente. Ne modifie aucune donnée existante. |

La base de production était à la version 0. Elle est passée à la version 1 le 2026-12-03, après une sauvegarde de pré-migration. Les comptages métier ont été vérifiés avant et après (voir `PROJECT_STATUS.md`).

## Commandes

```powershell
python -m fssc.core status      # version, migrations en attente, échecs éventuels
python -m fssc.core migrate     # sauvegarde préalable puis migrations en attente
```

Au démarrage de l'application, la même opération est lancée une fois par processus.

## Ajouter une migration (procédure)

1. Ajouter une fonction `_nom_vN(conn)` dans `fssc/core/migrations.py`. Elle doit être **idempotente** (`IF NOT EXISTS`, vérification des colonnes) et ne jamais supprimer de données.
2. Ajouter `Migration(N, "description", _nom_vN)` à la fin de `MIGRATIONS`.
3. Ajouter un test dans `tests/test_core.py` : migration sur une base de test, puis vérification du résultat et de la reprise.
4. Tester sur une copie de la base réelle avant de lancer sur la base réelle.
5. Lancer `python -m fssc.core status`, puis `python -m fssc.core migrate`.

## En cas d'échec

- Le message indique la version et la cause.
- La base est restée dans l'état précédent (transaction annulée).
- La sauvegarde de pré-migration est disponible dans `backups/pre_migration/`.
- Corriger la cause, puis relancer. Si la tentative apparaît comme `running`, vérifier la base (`PRAGMA integrity_check`) avant de modifier `schema_migrations` manuellement.

## Limites

- SQLite ne permet pas toujours de modifier une colonne ou de supprimer une colonne dans une transaction ; les migrations futures devront être conçues en ajout.
- Les anciennes modifications faites à la volée avant cette phase (colonne `second_confirme_le`) sont couvertes par la migration 1 et restent idempotentes.
