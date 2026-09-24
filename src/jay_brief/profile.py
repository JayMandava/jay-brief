"""BriefProfile: the one file that makes jay-brief work for a given brand.

Everything brand-specific — which hostnames are "this brand" across
environments, what its disclaimer text should read, which typos of its own
name to watch for, how its content cards are marked up — lives in one of
these, not in code. A profile is small enough to write by hand and stable
enough to be loaded by a future service instead of a file.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from jay_brief.core.urls import EnvironmentMap

SUPPORTED_SCHEMA_VERSION = 1


class ProfileError(ValueError):
    """Raised when a profile file is missing required fields or malformed."""


@dataclass(frozen=True)
class BriefProfile:
    schema_version: int
    name: str
    slug: str
    environment_map: EnvironmentMap
    disclaimers: list[str] = field(default_factory=list)
    brand_name_correct: str | None = None
    brand_name_typos: list[str] = field(default_factory=list)
    card_selectors: list[str] = field(default_factory=list)
    allowed_external_domains: list[str] = field(default_factory=list)

    @property
    def environments(self) -> dict[str, str]:
        return dict(self.environment_map.environments)


def _require(data: dict[str, Any], key: str, *, context: str) -> Any:
    if key not in data or data[key] in (None, ""):
        raise ProfileError(f"{context}: missing required field '{key}'")
    return data[key]


def load_profile(path: Path | str) -> BriefProfile:
    path = Path(path)
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as exc:
        raise ProfileError(f"{path}: invalid YAML ({exc})") from exc

    context = str(path)
    version = raw.get("schema_version")
    if version != SUPPORTED_SCHEMA_VERSION:
        raise ProfileError(
            f"{context}: schema_version must be {SUPPORTED_SCHEMA_VERSION}, got {version!r}"
        )

    name = _require(raw, "name", context=context)
    environments = _require(raw, "environments", context=context)
    if not isinstance(environments, dict) or not environments:
        raise ProfileError(f"{context}: 'environments' must be a non-empty mapping")

    slug = raw.get("slug") or name.lower().replace(" ", "-")
    brand = raw.get("brand_name", {}) or {}

    return BriefProfile(
        schema_version=version,
        name=name,
        slug=slug,
        environment_map=EnvironmentMap(environments=dict(environments)),
        disclaimers=list(raw.get("disclaimers", []) or []),
        brand_name_correct=brand.get("correct"),
        brand_name_typos=list(brand.get("common_typos", []) or []),
        card_selectors=list(raw.get("card_selectors", []) or []),
        allowed_external_domains=list(raw.get("allowed_external_domains", []) or []),
    )
