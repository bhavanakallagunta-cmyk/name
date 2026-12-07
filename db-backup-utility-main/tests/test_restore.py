import sqlite3

import pytest

from src.backup import create_backup
from src.restore import restore_backup


def make_db(path, rows):
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)")
    conn.executemany("INSERT INTO items (name) VALUES (?)", [(r,) for r in rows])
    conn.commit()
    conn.close()


def test_restore_round_trip_preserves_data(tmp_path):
    db_path = tmp_path / "app.sqlite3"
    make_db(db_path, ["alice", "bob", "carol"])
    backup_dir = tmp_path / "backups"

    backup_path = create_backup(db_path, backup_dir)
    restored_path = tmp_path / "restored.sqlite3"
    restore_backup(backup_path, restored_path)

    conn = sqlite3.connect(restored_path)
    names = [row[0] for row in conn.execute("SELECT name FROM items ORDER BY id")]
    conn.close()

    assert names == ["alice", "bob", "carol"]


def test_restore_refuses_to_overwrite_an_existing_file(tmp_path):
    db_path = tmp_path / "app.sqlite3"
    make_db(db_path, ["x"])
    backup_dir = tmp_path / "backups"
    backup_path = create_backup(db_path, backup_dir)

    target = tmp_path / "existing.sqlite3"
    target.write_text("do not overwrite me")

    with pytest.raises(FileExistsError):
        restore_backup(backup_path, target)

    assert target.read_text() == "do not overwrite me"


def test_backup_survives_a_concurrent_uncommitted_transaction(tmp_path):
    """The whole point of using sqlite3's online Backup API instead of a
    plain file copy: taking a backup while another connection holds an
    open, uncommitted write transaction must not crash or corrupt the
    backup -- it should still produce a valid, queryable database."""
    db_path = tmp_path / "app.sqlite3"
    make_db(db_path, ["initial"])
    backup_dir = tmp_path / "backups"

    writer = sqlite3.connect(db_path)
    writer.execute("BEGIN")
    writer.execute("INSERT INTO items (name) VALUES ('mid-transaction')")

    backup_path = create_backup(db_path, backup_dir)

    writer.commit()
    writer.close()

    restored_path = tmp_path / "restored.sqlite3"
    restore_backup(backup_path, restored_path)
    restored_conn = sqlite3.connect(restored_path)
    count = restored_conn.execute("SELECT COUNT(*) FROM items").fetchone()[0]
    restored_conn.close()

    assert count >= 1
