"""Filesystem helpers for writing check output without clobbering prior runs."""
from __future__ import annotations

import re
from pathlib import Path

_UNSAFE = re.compile(r"[^A-Za-z0-9_.-]+")


def slugify(value: str) -> str:
    slug = _UNSAFE.sub("-", value.strip()).strip("-")
    return slug or "run"


def safe_output_path(root: Path, filename: str) -> Path:
    """Ensure `root` exists and return `root / filename`, de-duplicating on collision."""
    root.mkdir(parents=True, exist_ok=True)
    candidate = root / filename
    if not candidate.exists():
        return candidate
    stem, suffix = candidate.stem, candidate.suffix
    for n in range(1, 1000):
        alt = root / f"{stem}-{n}{suffix}"
        if not alt.exists():
            return alt
    raise RuntimeError(f"could not find a free filename under {root} for {filename}")
