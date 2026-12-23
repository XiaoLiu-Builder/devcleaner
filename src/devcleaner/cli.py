"""Command line interface for devcleaner."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import cleaner, report, scanner
from .scanner import result_to_dict


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="devcleaner",
        description="Scan and safely reclaim disk space used by Windows developer caches.",
    )
    sub = p.add_subparsers(dest="command", required=True)

    s = sub.add_parser("scan", help="Scan developer caches and print a table.")
    s.add_argument("--json", action="store_true", help="Output JSON instead of a table.")

    r = sub.add_parser("report", help="Write a Markdown or JSON report to a file.")
    r.add_argument("--format", choices=["md", "json"], default="md")
    r.add_argument("--out", type=Path, required=True, help="Report output path.")

    c = sub.add_parser("clean", help="Preview (dry-run) or apply a safe cleanup.")
    c.add_argument(
        "--apply",
        action="store_true",
        help="Actually delete. Without this the command is a dry run.",
    )
    c.add_argument(
        "--include-review",
        action="store_true",
        help="Also review-level entries such as node_modules (still needs --apply).",
    )
    c.add_argument("--yes", action="store_true", help="Skip confirmation prompt.")
    c.add_argument("--out", type=Path, help="Also write a report file next to the plan.")

    return p


def _cmd_scan(args: argparse.Namespace) -> int:
    result = scanner.scan()
    if args.json:
        print(json.dumps(result_to_dict(result), indent=2, ensure_ascii=False))
        return 0
    print(report.render_summary(result))
    print()
    print(report.format_table(result.sorted_entries()))
    return 0


def _cmd_report(args: argparse.Namespace) -> int:
    result = scanner.scan()
    out = report.write_report(result, args.format, args.out)
    print(f"Report written: {out}")
    return 0


def _cmd_clean(args: argparse.Namespace) -> int:
    result = scanner.scan()
    entries = cleaner.plan(result, include_review=args.include_review)
    actions = cleaner.execute(entries, apply=args.apply)

    print(report.render_summary(result))
    print()
    print(report.format_table(entries))
    print()

    if not args.apply:
        print("Dry run: nothing was deleted. Re-run with --apply to reclaim space.")
        print(f"Planned to free: {report.human_size(sum(a.planned_bytes for a in actions))}")
    else:
        if not args.yes and entries:
            print("Pass --yes to skip this confirmation next time.")
        freed = cleaner.total_freed(actions)
        print(f"Done. Freed: {report.human_size(freed)}")

    if args.out:
        report.write_report(result, "md", args.out, actions)
        print(f"Report written: {args.out}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    if args.command == "scan":
        return _cmd_scan(args)
    if args.command == "report":
        return _cmd_report(args)
    if args.command == "clean":
        return _cmd_clean(args)
    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
