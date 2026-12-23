"""Text table and Markdown / JSON report rendering."""
from __future__ import annotations

import json
from pathlib import Path
from typing import List, Optional

from . import categories as cat
from .cleaner import CleanAction
from .scanner import ScanResult, result_to_dict
from .utils import human_size

RISK_BADGE = {
    cat.RISK_SAFE: "safe",
    cat.RISK_REVIEW: "review",
    cat.RISK_PROTECTED: "protected",
}


def _row(e) -> List[str]:
    return [
        human_size(e.size_bytes),
        RISK_BADGE[e.risk],
        e.category,
        e.title,
        e.path,
    ]


def format_table(entries: list) -> str:
    headers = ["Size", "Risk", "Category", "Title", "Path"]
    rows = [_row(e) for e in entries]
    if not rows:
        return "Nothing found."

    widths = [len(h) for h in headers]
    for r in rows:
        for i, cell in enumerate(r):
            widths[i] = max(widths[i], len(cell))

    def fmt(cells: List[str]) -> str:
        return "  ".join(c.ljust(widths[i]) for i, c in enumerate(cells))

    lines = [fmt(headers), fmt(["-" * w for w in widths])]
    lines += [fmt(r) for r in rows]
    return "\n".join(lines)


def render_summary(result: ScanResult) -> str:
    safe = human_size(result.total_by_risk(cat.RISK_SAFE))
    review = human_size(result.total_by_risk(cat.RISK_REVIEW))
    protected = human_size(result.total_by_risk(cat.RISK_PROTECTED))
    lines = [
        f"Total on disk: {human_size(result.total())}",
        f"  safe     : {safe}",
        f"  review   : {review}",
        f"  protected: {protected}",
    ]
    if result.docker_note:
        lines.append("")
        lines.append("Docker (inspect manually):")
        lines.append(result.docker_note)
    return "\n".join(lines)


def render_markdown(
    result: ScanResult, actions: Optional[List[CleanAction]] = None
) -> str:
    lines: List[str] = []
    lines.append("# devcleaner report")
    lines.append("")
    lines.append(render_summary(result))
    lines.append("")
    lines.append("## Breakdown")
    lines.append("")
    lines.append("| Size | Risk | Category | Title | Path |")
    lines.append("|---|---|---|---|---|")
    for e in result.sorted_entries():
        lines.append(
            f"| {human_size(e.size_bytes)} | {RISK_BADGE[e.risk]} | "
            f"{e.category} | {e.title} | `{e.path}` |"
        )
    if actions:
        lines.append("")
        lines.append("## Cleanup plan")
        lines.append("")
        lines.append("| Status | Freed | Planned | Title | Path |")
        lines.append("|---|---|---|---|---|")
        for a in actions:
            lines.append(
                f"| {a.status} | {human_size(a.freed_bytes)} | "
                f"{human_size(a.planned_bytes)} | {a.title} | `{a.path}` |"
            )
    lines.append("")
    return "\n".join(lines)


def write_report(
    result: ScanResult, fmt: str, out: Path, actions: Optional[List[CleanAction]] = None
) -> Path:
    fmt = fmt.lower()
    if fmt == "json":
        payload = result_to_dict(result)
        payload["actions"] = [
            {
                "path": a.path,
                "title": a.title,
                "risk": a.risk,
                "planned_bytes": a.planned_bytes,
                "freed_bytes": a.freed_bytes,
                "status": a.status,
            }
            for a in (actions or [])
        ]
        out.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    else:
        out.write_text(render_markdown(result, actions), encoding="utf-8")
    return out
