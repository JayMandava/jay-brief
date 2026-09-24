"""Small runtime helpers (timestamps, etc.) shared across checks."""
from __future__ import annotations

from datetime import datetime, timezone


def format_timestamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
