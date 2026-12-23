<div align="center">

# devcleaner

**Know what's eating your C: drive, and reclaim it safely — built for developers on Windows.**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows-0078D6.svg)](#)
[![Status](https://img.shields.io/badge/status-MVP-orange.svg)](#roadmap)

[English](./README.md) · [简体中文](./README.zh-CN.md)

</div>

## Why

Your C: drive fills up fast as a developer — but generic cleaners don't understand your world.
They miss `node_modules`, npm/pip/conda caches, downloaded model weights, WSL/Hyper-V disks and
Docker data, and they make you guess what is safe to delete.

**devcleaner** scans the things a Windows developer actually accumulates, sorts them into a clear
three-level safety model, and shows you a dry-run plan before anything is touched.

## What you get

```text
$ devcleaner scan

Total on disk: 256.0 MB
  safe     : 256.0 MB
  review   : 0 B
  protected: 0 B

Docker (inspect manually):
Docker CLI not found (skipped).

Size      Risk  Category     Title         Path
--------  ----  -----------  ------------  -----------------------------------------
236.7 MB  safe  System temp  User TEMP     C:\Users\Administrator\AppData\Local\Temp
 19.3 MB  safe  System temp  Windows Temp  C:\Windows\Temp
```

- **Developer-aware** — package caches, project dependencies, model weights, virtual disks, Docker.
- **Three-level safety model** — `safe` auto-cleanable, `review` needs your call, `protected` never auto-deleted.
- **Dry-run by default** — preview the plan first; nothing is deleted unless you pass `--apply`.
- **Zero hard dependencies** — runs on the Python standard library; installs in seconds.
- **Reports** — export a Markdown or JSON report for your records or CI.

## Quick start

> Requires Python 3.11+ on Windows.

### From source

```bash
git clone https://github.com/XiaoLiu-Builder/devcleaner.git
cd devcleaner
pip install -e .
```

### Run without installing

```bash
set PYTHONPATH=src
python -m devcleaner scan
```

## Commands

| Command | What it does |
|---|---|
| `devcleaner scan` | Scan caches and print a size-sorted table. |
| `devcleaner scan --json` | Same scan as JSON. |
| `devcleaner report --format md --out report.md` | Write a Markdown report. |
| `devcleaner report --format json --out report.json` | Write a JSON report. |
| `devcleaner clean` | **Dry run** — show what would be freed, delete nothing. |
| `devcleaner clean --apply` | Actually remove `safe` entries. |
| `devcleaner clean --include-review --apply` | Also clear `review` entries (e.g. `node_modules`). |

## Safety model

| Risk | Meaning | Auto-cleaned? | Examples |
|---|---|---|---|
| `safe` | Regenerable cache | Yes, with `--apply` | npm/pip/conda/pnpm/yarn cache, temp folders |
| `review` | Reinstallable dependency | Only with `--include-review` | `node_modules`, `__pycache__` |
| `protected` | Weights / disks / volumes | **Never** | Hugging Face & Ollama weights, WSL/Hyper-V `.vhdx`, Docker data |

> Model weights and virtual disks are listed so you see how much space they use, but devcleaner
> will **never** delete them on its own.

## What it scans

- **Package caches** — npm, pip, conda, Yarn, pnpm
- **Project dependencies** — `node_modules`, `__pycache__`
- **Model weights** — Hugging Face, Ollama, Torch Hub
- **Virtual disks** — WSL / Hyper-V `.vhdx` / `.vhd` (reported only)
- **System temp** — user TEMP, Windows Temp
- **Docker** — `docker system df` summary for manual review

## Roadmap

- [ ] Colored tables via optional `rich` dependency
- [ ] More caches: Gradle/Maven, Go build cache, Cargo registry, VS Code & Electron cache
- [ ] Interactive tree view of disk usage
- [ ] Config file with include/exclude rules
- [ ] Scheduled / one-tap cleanup from the system tray
- [ ] Optional GUI

## Contributing

Issues and PRs are welcome. Read the roadmap above, pick an item, and open an issue first if you
want to discuss a change. Keep the standard-library-first principle: new hard dependencies need a
good reason.

## License

[MIT](./LICENSE)
