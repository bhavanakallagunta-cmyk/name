"""Creates and prunes compressed SQLite backups.

Uses SQLite's own online Backup API (`sqlite3.Connection.backup`) rather
than copying the database file directly. A raw file copy can grab a
database mid-write and end up with a torn, inconsistent snapshot; the
Backup API copies page by page through SQLite itself, so the result is
always a valid, consistent database even if something else is writing to
the source concurrently.
"""

import gzip
import os
import shutil
import sqlite3
from datetime import datetime, timezone
from pathlib import Path


def create_backup(db_path: Path, backup_dir: Path, *, keep: int | None = None) -> Path:
    db_path = Path(db_path)
    backup_dir = Path(backup_dir)
    backup_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%f")
    unique = os.urandom(3).hex()
    raw_backup_path = backup_dir / f"{db_path.stem}-{timestamp}-{unique}.sqlite3"
    compressed_path = raw_backup_path.with_suffix(raw_backup_path.suffix + ".gz")

    source = sqlite3.connect(db_path)
    try:
        dest = sqlite3.connect(raw_backup_path)
        try:
            source.backup(dest)
        finally:
            dest.close()
    finally:
        source.close()

    with open(raw_backup_path, "rb") as f_in, gzip.open(compressed_path, "wb") as f_out:
        shutil.copyfileobj(f_in, f_out)
    raw_backup_path.unlink()

    if keep is not None:
        prune_old_backups(db_path, backup_dir, keep)

    return compressed_path


def list_backups(db_path: Path, backup_dir: Path) -> list[Path]:
    """Backups for db_path, oldest first (filenames sort chronologically)."""
    db_path = Path(db_path)
    backup_dir = Path(backup_dir)
    if not backup_dir.exists():
        return []
    return sorted(backup_dir.glob(f"{db_path.stem}-*.sqlite3.gz"))


def prune_old_backups(db_path: Path, backup_dir: Path, keep: int) -> list[Path]:
    """Deletes every backup for db_path except the `keep` most recent ones.
    Returns the paths that were deleted."""
    backups = list_backups(db_path, backup_dir)
    to_delete = backups[:-keep] if keep > 0 else backups
    for path in to_delete:
        path.unlink()
    return to_delete
