import argparse
import sys
from pathlib import Path

from src.backup import create_backup, list_backups
from src.restore import restore_backup


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="db-backup-utility")
    sub = parser.add_subparsers(dest="command", required=True)

    backup_p = sub.add_parser("backup", help="create a compressed backup")
    backup_p.add_argument("db_path", type=Path)
    backup_p.add_argument("--backup-dir", type=Path, default=Path("backups"))
    backup_p.add_argument("--keep", type=int, default=None, help="keep only the N most recent backups")

    list_p = sub.add_parser("list", help="list existing backups, oldest first")
    list_p.add_argument("db_path", type=Path)
    list_p.add_argument("--backup-dir", type=Path, default=Path("backups"))

    restore_p = sub.add_parser("restore", help="restore a backup to a new file")
    restore_p.add_argument("backup_path", type=Path)
    restore_p.add_argument("target_path", type=Path)

    args = parser.parse_args(argv)

    if args.command == "backup":
        path = create_backup(args.db_path, args.backup_dir, keep=args.keep)
        print(f"Backup written to {path}")
        return 0

    if args.command == "list":
        backups = list_backups(args.db_path, args.backup_dir)
        if not backups:
            print("No backups found.")
        for path in backups:
            print(path)
        return 0

    if args.command == "restore":
        path = restore_backup(args.backup_path, args.target_path)
        print(f"Restored to {path}")
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
