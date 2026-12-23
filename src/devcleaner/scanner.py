"""Disk scanner: turns the category registry into sized scan entries."""
from __future__ import annotations

import json
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional

from . import categories as cat
from .utils import dir_size, expand


@dataclass
class Entry:
    key: str
    category: str
    risk: str
    title: str
    description: str
    path: str
    size_bytes: int
    exists: bool
    readable: bool = True


@dataclass
class ScanResult:
    entries: List[Entry] = field(default_factory=list)
    docker_note: str = ""

    # --- aggregations -----------------------------------------------------
    def total_by_risk(self, risk: str) -> int:
        return sum(e.size_bytes for e in self.entries if e.risk == risk)

    def total(self) -> int:
        return sum(e.size_bytes for e in self.entries)

    def by_category(self) -> dict[str, int]:
        agg: dict[str, int] = {}
        for e in self.entries:
            agg[e.category] = agg.get(e.category, 0) + e.size_bytes
        return dict(sorted(agg.items(), key=lambda kv: kv[1], reverse=True))

    def sorted_entries(self) -> List[Entry]:
        return sorted(self.entries, key=lambda e: e.size_bytes, reverse=True)


def _resolve_target(t: cat.Target) -> List[Path]:
    paths: List[Path] = []
    if t.resolver is not None:
        try:
            paths.extend(t.resolver())
        except (OSError, PermissionError):
            pass
    paths.extend(p for p in t.paths if str(p))
    # de-duplicate
    seen, out = set(), []
    for p in paths:
        if str(p) not in seen:
            seen.add(str(p))
            out.append(p)
    return out


def _probe_docker() -> str:
    """Collect a Docker disk-usage note. Docker is never auto-cleaned."""
    try:
        proc = subprocess.run(
            ["docker", "system", "df"],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        if proc.returncode == 0 and proc.stdout.strip():
            return proc.stdout.strip()
        return "Docker CLI not found (skipped)."
    except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
        return "Docker CLI not found (skipped)."


def scan() -> ScanResult:
    result = ScanResult()
    for target in cat.build_targets():
        paths = _resolve_target(target)
        if not paths:
            continue
        for path in paths:
            if not path.exists():
                continue
            size, _ = dir_size(path)
            result.entries.append(
                Entry(
                    key=target.key,
                    category=target.category,
                    risk=target.risk,
                    title=target.title,
                    description=target.description,
                    path=str(path),
                    size_bytes=size,
                    exists=True,
                    readable=True,
                )
            )
    result.docker_note = _probe_docker()
    return result


def result_to_dict(result: ScanResult) -> dict:
    return {
        "total_bytes": result.total(),
        "by_risk": {
            risk: result.total_by_risk(risk)
            for risk in (cat.RISK_SAFE, cat.RISK_REVIEW, cat.RISK_PROTECTED)
        },
        "by_category": result.by_category(),
        "docker_note": result.docker_note,
        "entries": [
            {
                "key": e.key,
                "category": e.category,
                "risk": e.risk,
                "title": e.title,
                "path": e.path,
                "size_bytes": e.size_bytes,
                "exists": e.exists,
            }
            for e in result.sorted_entries()
        ],
    }
