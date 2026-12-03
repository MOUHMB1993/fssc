"""Command line for foundations (phase 0b).

  python -m fssc.core status                      état de la base et des migrations
  python -m fssc.core backup                      sauvegarde du jour (si absente)
  python -m fssc.core migrate                     migrations (avec sauvegarde préalable)
  python -m fssc.core restore FICHIER --confirmer restauration explicite (sauvegarde de sécurité d'abord)
  python -m fssc.core confidentialite             liste les documents contractuels détectés
"""

import argparse
import sys
from pathlib import Path

from fssc.core import backup as bk
from fssc.core import confidentiality, migrations, restore, startup


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="python -m fssc.core", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    sub.add_parser("backup")
    sub.add_parser("migrate")
    rs = sub.add_parser("restore")
    rs.add_argument("fichier", type=Path)
    rs.add_argument("--confirmer", action="store_true", help="obligatoire pour restaurer")
    sub.add_parser("confidentialite")
    args = parser.parse_args(argv)

    if args.cmd == "status":
        st = startup.describe()
        print(f"Version de schéma : {st['version']} (dernière : {st['latest']})")
        print(f"Migrations en attente : {st['pending'] or 'aucune'}")
        if st["interrupted"]:
            print(f"ATTENTION, migration interrompue : {st['interrupted']}")
        if st["last_failure"]:
            print(f"Dernier échec : {st['last_failure']}")
        for folder in (bk.DAILY, bk.PRE_MIGRATION, bk.PRE_RESTORE):
            files = bk.list_backups(folder)
            print(f"{folder.name} : {len(files)} fichier(s)")
        return 0

    if args.cmd == "backup":
        created = bk.ensure_daily_backup(bk.DB_PATH)
        print(f"Sauvegarde créée : {created.name}" if created else "Aucune nouvelle sauvegarde (déjà faite aujourd'hui ou échec, voir logs/backup.log).")
        return 0

    if args.cmd == "migrate":
        result = startup.run_startup(bk.DB_PATH)
        if result["error"]:
            print(f"Erreur : {result['error']}", file=sys.stderr)
            return 1
        print(f"Migrations appliquées : {result['migrated'] or 'aucune'}")
        if result.get("pre_migration_backup"):
            print(f"Sauvegarde avant migration : {result['pre_migration_backup']}")
        return 0

    if args.cmd == "restore":
        try:
            safety = restore.restore(args.fichier, bk.DB_PATH, confirm=args.confirmer)
        except restore.RestoreError as exc:
            print(f"Restauration refusée : {exc}", file=sys.stderr)
            return 1
        print(f"Restauration terminée. Sauvegarde de sécurité : {safety}")
        return 0

    if args.cmd == "confidentialite":
        rep = confidentiality.report()
        print("Fichiers contractuels dans data/converted (exclus de Git) :")
        for f in rep["converted_files"]:
            print("  ", f)
        print(f"Documents contractuels dans l'index : {len(rep['indexed_documents'])} "
              f"({rep['indexed_passages']} passages)")
        for d in rep["indexed_documents"]:
            print("  ", d)
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
