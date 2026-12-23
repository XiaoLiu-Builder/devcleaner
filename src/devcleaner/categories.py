"""Registry of the things devcleaner knows how to look at.

Risk levels
-----------
``safe``      : regenerable cache, safe to remove automatically.
``review``    : needs a human decision (e.g. node_modules -> reinstall deps).
``protected`` : reported only, NEVER deleted automatically (weights, disks).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, List

from .utils import expand

RISK_SAFE = "safe"
RISK_REVIEW = "review"
RISK_PROTECTED = "protected"


@dataclass
class Target:
    key: str
    category: str
    risk: str
    title: str
    description: str
    paths: List[Path] = field(default_factory=list)
    # Optional dynamic resolver used for things that need discovery (e.g. node_modules).
    resolver: Callable[[], List[Path]] | None = None


def _env(name: str) -> str:
    import os

    return os.environ.get(name, "")


def build_targets() -> List[Target]:
    """Return the static, well-known cache locations for a Windows dev box."""
    targets: List[Target] = []

    # --- Package manager caches (safe) -------------------------------------
    targets += [
        Target(
            key="npm-cache",
            category="Package cache",
            risk=RISK_SAFE,
            title="npm cache",
            description="Downloaded npm tarballs; repopulated on next install.",
            paths=[expand(_env("LOCALAPPDATA") + r"\npm-cache")],
        ),
        Target(
            key="pip-cache",
            category="Package cache",
            risk=RISK_SAFE,
            title="pip cache",
            description="Cached wheels and downloaded sdists for pip.",
            paths=[expand(_env("LOCALAPPDATA") + r"\pip\Cache")],
        ),
        Target(
            key="conda-pkgs",
            category="Package cache",
            risk=RISK_SAFE,
            title="conda pkgs cache",
            description="Unpacked conda package archives in pkgs/.",
            paths=[
                expand(r"~\miniconda3\pkgs"),
                expand(r"~\anaconda3\pkgs"),
                expand(_env("USERPROFILE") + r"\AppData\Local\conda\conda\pkgs"),
            ],
        ),
        Target(
            key="yarn-cache",
            category="Package cache",
            risk=RISK_SAFE,
            title="Yarn cache",
            description="Yarn offline mirror cache.",
            paths=[expand(_env("LOCALAPPDATA") + r"\Yarn\Cache")],
        ),
        Target(
            key="pnpm-store",
            category="Package cache",
            risk=RISK_SAFE,
            title="pnpm content-addressable store",
            description="pnpm global content store; hard-linked into projects.",
            paths=[expand(_env("LOCALAPPDATA") + r"\pnpm\store")],
        ),
    ]

    # --- Python build artifacts (review) -----------------------------------
    targets += [
        Target(
            key="pycache",
            category="Build artifacts",
            risk=RISK_REVIEW,
            title="Python __pycache__ / *.pyc",
            description="Bytecode cache; rebuilt automatically on next run.",
            resolver=lambda: _find_dirs(
                name="__pycache__", roots=_default_roots(), max_depth=4
            ),
        ),
        Target(
            key="node-modules",
            category="Project dependencies",
            risk=RISK_REVIEW,
            title="node_modules",
            description="Installed JS dependencies; deleting means `npm i` again.",
            resolver=lambda: _find_dirs(
                name="node_modules", roots=_default_roots(), max_depth=4
            ),
        ),
    ]

    # --- Model / weights cache (protected) ---------------------------------
    targets += [
        Target(
            key="hf-cache",
            category="Model weights",
            risk=RISK_PROTECTED,
            title="Hugging Face cache",
            description="Downloaded model weights / datasets (re-downloadable).",
            paths=[expand(r"~\.cache\huggingface")],
        ),
        Target(
            key="ollama-models",
            category="Model weights",
            risk=RISK_PROTECTED,
            title="Ollama models",
            description="Pulled Ollama blobs; only remove if you don't need them.",
            paths=[expand(_env("LOCALAPPDATA") + r"\ollama\models")],
        ),
        Target(
            key="torch-hub",
            category="Model weights",
            risk=RISK_PROTECTED,
            title="Torch Hub cache",
            description="Cached torch hub checkpoints and repos.",
            paths=[expand(r"~\.cache\torch")],
        ),
    ]

    # --- Virtual disks (protected) -----------------------------------------
    targets += [
        Target(
            key="wsl-hdd",
            category="Virtual disks",
            risk=RISK_PROTECTED,
            title="WSL / Hyper-V virtual disks (.vhdx)",
            description="WSL distros and VM disks. Inspect manually; never auto-delete.",
            resolver=lambda: _find_vhdx(_default_roots()),
        ),
    ]

    # --- System temp (safe) --------------------------------------------------
    targets += [
        Target(
            key="temp-user",
            category="System temp",
            risk=RISK_SAFE,
            title="User TEMP",
            description="Per-user temporary files.",
            paths=[expand(_env("TEMP"))],
        ),
        Target(
            key="temp-windows",
            category="System temp",
            risk=RISK_SAFE,
            title="Windows Temp",
            description="System-wide temporary directory (needs admin to clear fully).",
            paths=[expand(r"C:\Windows\Temp")],
        ),
    ]

    return targets


def _default_roots() -> list[Path]:
    import os

    roots = [Path(os.environ.get("USERPROFILE", expand("~")))]
    for sub in ("Desktop", "Documents", "Projects", "Code", "dev"):
        roots.append(expand(os.environ.get("USERPROFILE", "~")) / sub)
    # De-duplicate while preserving order.
    seen, out = set(), []
    for r in roots:
        if str(r) not in seen:
            seen.add(str(r))
            out.append(r)
    return out


def _find_dirs(name: str, roots: list[Path], max_depth: int) -> list[Path]:
    """Discover directories named *name* under roots, depth-limited."""
    found: list[Path] = []
    for root in roots:
        if not root.exists():
            continue
        root_depth = len(root.parts)
        try:
            for dirpath, dirnames, _ in os_walk(root):
                # Prune heavy / irrelevant folders.
                dirnames[:] = [
                    d
                    for d in dirnames
                    if d
                    not in {
                        ".git",
                        "node_modules",
                        ".venv",
                        "venv",
                        "__pycache__",
                        ".next",
                        "dist",
                        "build",
                    }
                ]
                if len(Path(dirpath).parts) - root_depth >= max_depth:
                    dirnames[:] = []
                if Path(dirpath).name == name:
                    found.append(Path(dirpath))
        except (OSError, PermissionError):
            continue
    return found


def _find_vhdx(roots: list[Path]) -> list[Path]:
    """List .vhdx/.vhd files under roots (size reported, never deleted)."""
    out: list[Path] = []
    for root in roots:
        if not root.exists():
            continue
        try:
            for dirpath, _, filenames in os_walk(root):
                for fn in filenames:
                    if fn.lower().endswith((".vhdx", ".vhd")):
                        out.append(Path(dirpath) / fn)
        except (OSError, PermissionError):
            continue
    return out


def os_walk(root: Path):
    import os

    return os.walk(root, followlinks=False)
