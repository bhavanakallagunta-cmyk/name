"""Restores a backup produced by `src.backup.create_backup`."""

import gzip
import shutil
from pathlib import Path


def restore_backup(backup_path: Path, target_path: Path) -> Path:
    """Decompresses `backup_path` into `target_path`. Refuses to overwrite
    an existing file, so a mistaken restore can't silently destroy live
    data -- restore to a fresh path and swap it in deliberately instead."""
    backup_path = Path(backup_path)
    target_path = Path(target_path)

    if target_path.exists():
        raise FileExistsError(
            f"{target_path} already exists; refusing to overwrite. "
            "Restore to a new path and swap it in manually."
        )

    with gzip.open(backup_path, "rb") as f_in, open(target_path, "wb") as f_out:
        shutil.copyfileobj(f_in, f_out)

    return target_path
