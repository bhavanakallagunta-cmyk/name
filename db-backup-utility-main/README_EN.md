<p align="right"><a href="README.md">🇷🇺 Русский</a> · 🇬🇧 <b>English</b></p>

# 💾 db-backup-utility

A SQLite backup utility — pure stdlib Python (`sqlite3`, `gzip`,
`shutil`). The key detail: backups go through SQLite's **built-in Online
Backup API** (`Connection.backup()`), not a plain file copy.

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white)
![CI](https://github.com/DevTuwkan4ik/db-backup-utility/actions/workflows/ci.yml/badge.svg)
![License](https://img.shields.io/badge/license-MIT-green?style=flat-square)

## ✨ Why not just `cp`

A plain file copy taken while the database is being written to can catch
it in an inconsistent, "torn" state — some pages old, some new.
`sqlite3.Connection.backup()` copies page by page through SQLite itself
and guarantees a consistent snapshot, even with an open, uncommitted
write transaction elsewhere. This is verified by a dedicated test: a
backup is taken while a write transaction is open on another connection,
and it neither crashes nor corrupts the data.

## 🧰 Features

- `backup <db> [--backup-dir DIR] [--keep N]` — a consistent snapshot +
  gzip compression + (optionally) rotation: keep only the N most recent
  backups
- `list <db> [--backup-dir DIR]` — backups, oldest first
- `restore <backup> <target>` — restores a backup; **refuses to
  overwrite** an existing file (no accidental data loss)

## 🚀 Usage

```bash
git clone https://github.com/DevTuwkan4ik/db-backup-utility.git
cd db-backup-utility

python -m src.cli backup app.sqlite3 --backup-dir backups --keep 7
# Backup written to backups/app-20260101T120000123456-a1b2c3.sqlite3.gz

python -m src.cli list app.sqlite3 --backup-dir backups
python -m src.cli restore backups/app-....sqlite3.gz app-restored.sqlite3
```

For real use, wire `backup` into cron with `--keep`.

## 🧪 Tests

```bash
pip install -r requirements.txt
pytest -v
```

14 tests: backup consistency (including under an open transaction),
rotation (`--keep`, including `keep=0`), `restore`'s overwrite
protection, and the CLI end to end via `main()`. CI additionally runs a
separate smoke test of the packaged CLI itself (`python -m src.cli ...`)
— not just pytest, but what a user would actually invoke.

## 🧱 Structure

```
db-backup-utility/
├── src/
│   ├── backup.py       # create_backup / list_backups / prune_old_backups
│   ├── restore.py        # restore_backup
│   └── cli.py               # argparse wiring
└── tests/
    ├── test_backup.py
    ├── test_restore.py
    └── test_cli.py
```

## 📝 License

[MIT](LICENSE)
