<p align="right">🇷🇺 <b>Русский</b> · <a href="README_EN.md">🇬🇧 English</a></p>

# 💾 db-backup-utility

Утилита резервного копирования SQLite — на чистом stdlib Python
(`sqlite3`, `gzip`, `shutil`). Ключевая деталь: бэкап делается через
**встроенный Online Backup API SQLite** (`Connection.backup()`), а не
простым копированием файла.

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white)
![CI](https://github.com/DevTuwkan4ik/db-backup-utility/actions/workflows/ci.yml/badge.svg)
![License](https://img.shields.io/badge/license-MIT-green?style=flat-square)

## ✨ Почему не просто `cp`

Обычное копирование файла БД, пока в неё идёт запись, может застать базу
в противоречивом, «разорванном» состоянии — часть страниц ещё старые,
часть уже новые. `sqlite3.Connection.backup()` копирует постранично
средствами самого SQLite и гарантирует консистентный снимок, даже если
параллельно открыта незакоммиченная транзакция. Это проверено отдельным
тестом: бэкап снимается прямо во время открытой транзакции записи в
другом соединении — и не падает, и не портит данные.

## 🧰 Возможности

- `backup <db> [--backup-dir DIR] [--keep N]` — консистентный снимок +
  gzip-сжатие + (опционально) ротация: оставить только N последних бэкапов
- `list <db> [--backup-dir DIR]` — список бэкапов, от старых к новым
- `restore <backup> <target>` — восстановление; **отказывается
  перезаписывать** существующий файл (никаких случайных потерь данных)

## 🚀 Использование

```bash
git clone https://github.com/DevTuwkan4ik/db-backup-utility.git
cd db-backup-utility

python -m src.cli backup app.sqlite3 --backup-dir backups --keep 7
# Backup written to backups/app-20260101T120000123456-a1b2c3.sqlite3.gz

python -m src.cli list app.sqlite3 --backup-dir backups
python -m src.cli restore backups/app-....sqlite3.gz app-restored.sqlite3
```

Для реального использования — добавь `backup` в cron с `--keep`.

## 🧪 Тесты

```bash
pip install -r requirements.txt
pytest -v
```

14 тестов: консистентность бэкапа (в т.ч. под открытой транзакцией),
ротация (`--keep`, включая `keep=0`), защита `restore` от перезаписи,
CLI end-to-end через `main()`. В CI дополнительно прогоняется отдельный
smoke-test самого упакованного CLI (`python -m src.cli ...`) — не только
pytest, но и то, что реально будет вызывать пользователь.

## 🧱 Структура

```
db-backup-utility/
├── src/
│   ├── backup.py       # create_backup / list_backups / prune_old_backups
│   ├── restore.py        # restore_backup
│   └── cli.py               # argparse-обвязка
└── tests/
    ├── test_backup.py
    ├── test_restore.py
    └── test_cli.py
```

## 📝 Лицензия

[MIT](LICENSE)
