import sqlite3

from src.backup import list_backups
from src.cli import main


def make_db(path, rows):
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)")
    conn.executemany("INSERT INTO items (name) VALUES (?)", [(r,) for r in rows])
    conn.commit()
    conn.close()


def test_cli_backup_and_list(tmp_path, capsys):
    db_path = tmp_path / "app.sqlite3"
    make_db(db_path, ["a"])
    backup_dir = tmp_path / "backups"

    code = main(["backup", str(db_path), "--backup-dir", str(backup_dir)])
    assert code == 0
    assert "Backup written to" in capsys.readouterr().out

    code = main(["list", str(db_path), "--backup-dir", str(backup_dir)])
    assert code == 0
    assert ".sqlite3.gz" in capsys.readouterr().out


def test_cli_list_with_no_backups(tmp_path, capsys):
    db_path = tmp_path / "app.sqlite3"
    make_db(db_path, ["a"])

    code = main(["list", str(db_path), "--backup-dir", str(tmp_path / "backups")])

    assert code == 0
    assert "No backups found." in capsys.readouterr().out


def test_cli_restore(tmp_path, capsys):
    db_path = tmp_path / "app.sqlite3"
    make_db(db_path, ["a", "b"])
    backup_dir = tmp_path / "backups"
    main(["backup", str(db_path), "--backup-dir", str(backup_dir)])
    capsys.readouterr()

    backup_path = list_backups(db_path, backup_dir)[0]
    restored = tmp_path / "restored.sqlite3"

    code = main(["restore", str(backup_path), str(restored)])

    assert code == 0
    assert restored.exists()
    conn = sqlite3.connect(restored)
    names = [r[0] for r in conn.execute("SELECT name FROM items ORDER BY id")]
    conn.close()
    assert names == ["a", "b"]


def test_cli_backup_respects_keep_flag(tmp_path):
    db_path = tmp_path / "app.sqlite3"
    make_db(db_path, ["a"])
    backup_dir = tmp_path / "backups"

    for _ in range(3):
        main(["backup", str(db_path), "--backup-dir", str(backup_dir), "--keep", "1"])

    assert len(list_backups(db_path, backup_dir)) == 1
