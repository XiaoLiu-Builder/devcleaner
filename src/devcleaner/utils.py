"""Shared filesystem / formatting helpers.

Pure standard library on purpose, so the tool installs and runs with zero
hard dependencies and works on a clean Python 3.11+ Windows box.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Tuple


def human_size(num: float) -> str:
    """Render a byte count as a human readable string (B / KB / MB / GB ...)."""
    if num is None:
        return "0 B"
    size = float(num)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if abs(size) < 1024.0 or unit == "TB":
            if unit == "B":
                return f"{int(size)} {unit}"
            return f"{size:.1f} {unit}"
        size /= 1024.0
    return f"{size:.1f} TB"


def expand(path: str | os.PathLike) -> Path:
    """Expand environment variables, ~ and return a Path."""
    return Path(os.path.expandvars(os.path.expanduser(str(path))))


def dir_size(root: Path) -> Tuple[int, int]:
    """Return (total_bytes, number_of_unreadable_entries) under *root*.

    Missing paths, permission errors and reparse points are tolerated so the
    scan never crashes on a single noisy directory.
    """
    total = 0
    errors = 0
    if not root.exists():
        return 0, 0
    try:
        for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
            for name in filenames:
                f = Path(dirpath) / name
                try:
                    # Skip reparse points / symlinks to avoid walking off disk.
                    if f.is_symlink():
                        continue
                    total += f.stat().st_size
                except (OSError, PermissionError):
                    errors += 1
    except (OSError, PermissionError):
        errors += 1
    return total, errors


def is_windows() -> bool:
    return sys.platform.startswith("win")


def safe_remove_tree_contents(path: Path) -> Tuple[int, int]:
    """Delete the *contents* of a cache directory but keep the folder itself.

    Returns (deleted_bytes, failed_entries). Protected callers are expected to
    check the risk level before invoking this.
    """
    import shutil

    freed = 0
    failed = 0
    if not path.exists():
        return 0, 0
    for child in list(path.iterdir()):
        try:
            size, _ = dir_size(child) if child.is_dir() else (
                child.stat().st_size, 0
            )
            if child.is_dir():
                shutil.rmtree(child)
            else:
                child.unlink()
            freed += size
        except (OSError, PermissionError):
            failed += 1
    return freed, failed
