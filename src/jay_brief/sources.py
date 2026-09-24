"""Loaders for the "source of truth" a brief is checked against.

v0.1 supports a plain CSV of expected URLs. Word/Excel deliverable parsing
(the richer source format most SEO/content vendors actually hand over)
lands in a later release behind the same `load_url_briefs`-shaped contract,
so checks never need to know which source format produced their rows.
"""
from __future__ import annotations

import csv
from pathlib import Path


class SourceError(ValueError):
    """Raised when a source file is missing required columns."""


def load_url_briefs(path: Path | str) -> list[dict[str, str]]:
    path = Path(path)
    with path.open(newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames is None or "expected_url" not in reader.fieldnames:
            raise SourceError(f"{path}: expected a CSV with an 'expected_url' column")
        return [
            {"expected_url": row["expected_url"].strip(), "label": (row.get("label") or "").strip()}
            for row in reader
            if row.get("expected_url", "").strip()
        ]
