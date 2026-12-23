"""Safe cleanup planner and executor.

Default mode is a dry run: nothing is deleted unless ``apply=True``.
Protected entries (weights, virtual disks) are never touched.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List

from . import categories as cat
from .scanner import Entry, ScanResult
from .utils import safe_remove_tree_contents


@dataclass
class CleanAction:
    path: str
    title: str
    risk: str
    planned_bytes: int
    freed_bytes: int = 0
    failed: int = 0
    status: str = "planned"  # planned | freed | failed | skipped


def plan(result: ScanResult, include_review: bool = False) -> List[Entry]:
    """Pick entries eligible for cleanup under the chosen policy."""
    chosen: List[Entry] = []
    for e in result.entries:
        if e.risk == cat.RISK_PROTECTED:
            continue
        if e.risk == cat.RISK_REVIEW and not include_review:
            continue
        if not e.exists:
            continue
        chosen.append(e)
    return chosen


def execute(
    entries: List[Entry], apply: bool = False
) -> List[CleanAction]:
    actions: List[CleanAction] = []
    for e in entries:
        action = CleanAction(
            path=e.path,
            title=e.title,
            risk=e.risk,
            planned_bytes=e.size_bytes,
        )
        if not apply:
            action.status = "planned (dry-run)"
            actions.append(action)
            continue
        freed, failed = safe_remove_tree_contents(Path(e.path))
        action.freed_bytes = freed
        action.failed = failed
        action.status = "freed" if failed == 0 else "failed"
        actions.append(action)
    return actions


def total_freed(actions: List[CleanAction]) -> int:
    return sum(a.freed_bytes for a in actions)
