import gzip
import sqlite3

from src.backup import create_backup, list_backups, prune_old_backups


def make_db(path, rows):
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT)")
    conn.executemany("INSERT INTO items (name) VALUES (?)", [(r,) for r in rows])
    conn.commit()
    conn.close()


def test_create_backup_produces_a_gz_file(tmp_path):
    db_path = tmp_path / "app.sqlite3"
    make_db(db_path, ["a", "b"])
    backup_dir = tmp_path / "backups"

    backup_path = create_backup(db_path, backup_dir)

    assert backup_path.exists()
    assert backup_path.name.endswith(".sqlite3.gz")


def test_backup_contains_a_consistent_copy_of_the_data(tmp_path):
    db_path = tmp_path / "app.sqlite3"
    make_db(db_path, ["alice", "bob"])
    backup_dir = tmp_path / "backups"

    backup_path = create_backup(db_path, backup_dir)

    restored_path = tmp_path / "restored.sqlite3"
    with gzip.open(backup_path, "rb") as f_in, open(restored_path, "wb") as f_out:
        f_out.write(f_in.read())

    conn = sqlite3.connect(restored_path)
    names = [row[0] for row in conn.execute("SELECT name FROM items ORDER BY id")]
    conn.close()

    assert names == ["alice", "bob"]


def test_list_backups_returns_them_oldest_first(tmp_path):
    db_path = tmp_path / "app.sqlite3"
    make_db(db_path, ["x"])
    backup_dir = tmp_path / "backups"

    create_backup(db_path, backup_dir)
    create_backup(db_path, backup_dir)

    backups = list_backups(db_path, backup_dir)
    assert len(backups) == 2
    assert backups == sorted(backups)


def test_list_backups_on_a_missing_directory_returns_empty():
    assert list_backups("app.sqlite3", "does-not-exist") == []


def test_create_backup_respects_keep(tmp_path):
    db_path = tmp_path / "app.sqlite3"
    make_db(db_path, ["x"])
    backup_dir = tmp_path / "backups"

    for _ in range(5):
        create_backup(db_path, backup_dir, keep=3)

    assert len(list_backups(db_path, backup_dir)) == 3


def test_prune_old_backups_keeps_only_the_newest_n(tmp_path):
    db_path = tmp_path / "app.sqlite3"
    make_db(db_path, ["x"])
    backup_dir = tmp_path / "backups"

    for _ in range(4):
        create_backup(db_path, backup_dir)

    deleted = prune_old_backups(db_path, backup_dir, keep=2)
    remaining = list_backups(db_path, backup_dir)

    assert len(deleted) == 2
    assert len(remaining) == 2
    assert set(deleted).isdisjoint(set(remaining))


def test_prune_keep_zero_deletes_everything(tmp_path):
    db_path = tmp_path / "app.sqlite3"
    make_db(db_path, ["x"])
    backup_dir = tmp_path / "backups"
    create_backup(db_path, backup_dir)
    create_backup(db_path, backup_dir)

    prune_old_backups(db_path, backup_dir, keep=0)

    assert list_backups(db_path, backup_dir) == []
