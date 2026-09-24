"""URL normalization and cross-environment comparison.

A brief specifies the production URL a page will eventually live at. QA
usually happens against a different environment (staging, a preview
deploy, a prelaunch host) before that URL goes live. Every brand wires up
its own hostnames for those environments through a `BriefProfile`
(`profile.py`); this module treats them as interchangeable for comparison
so a brief's production URL and a staging fetch of the same page are
recognized as the same page.
"""
from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from urllib.parse import parse_qsl, urlencode, urljoin, urlsplit

from jay_brief.core.text import strip_invisible_chars

_BRIEF_HOST_SENTINEL = "\0brief-host\0"


@dataclass(frozen=True)
class EnvironmentMap:
    """A brand's hostnames, keyed by environment name (e.g. "production", "staging")."""

    environments: Mapping[str, str]

    @property
    def hostnames(self) -> frozenset:
        return frozenset(host.lower() for host in self.environments.values())

    def host_for(self, environment: str) -> str | None:
        return self.environments.get(environment)


def _clean_url(value: str | None) -> str | None:
    value = strip_invisible_chars(value)
    if value is None:
        return None
    value = value.strip()
    return value or None


def retarget_url(url: str | None, *, environment_map: EnvironmentMap, target_environment: str) -> str | None:
    """Rewrite a URL's host to the given environment, if the host is one of this brand's own.

    A brief's production URL becomes the equivalent staging URL (or vice versa) so it can
    be fetched from the environment under test. URLs on other hosts (CDNs, partners,
    third-party links) are returned unchanged.
    """
    cleaned = _clean_url(url)
    if not cleaned:
        return cleaned
    target_host = environment_map.host_for(target_environment)
    if not target_host:
        return cleaned
    parts = urlsplit(cleaned)
    if parts.netloc.lower() not in environment_map.hostnames:
        return cleaned
    return parts._replace(netloc=target_host).geturl()


def _normalize_host(host: str, *, environment_map: EnvironmentMap | None) -> str:
    normalized = (host or "").strip().lower()
    if environment_map and normalized in environment_map.hostnames:
        return _BRIEF_HOST_SENTINEL
    return normalized


def _normalize_path(path: str) -> str:
    normalized = (path or "/").strip() or "/"
    if normalized != "/":
        normalized = normalized.rstrip("/")
        if not normalized.startswith("/"):
            normalized = f"/{normalized}"
    return normalized or "/"


def _normalize_query(query: str, *, allowed_keys: Iterable[str] | None = None) -> str:
    if not query:
        return ""
    pairs = parse_qsl(query, keep_blank_values=True)
    if allowed_keys is not None:
        allowed = {key.lower() for key in allowed_keys}
        pairs = [(key, value) for key, value in pairs if key.lower() in allowed]
    pairs.sort()
    return urlencode(pairs, doseq=True)


def comparable_url(
    url: str | None,
    *,
    environment_map: EnvironmentMap | None = None,
    base_url: str | None = None,
    include_query: bool = True,
    allowed_query_keys: Sequence[str] | None = None,
) -> str | None:
    """Return a normalized form of `url` suitable for equality comparison.

    Any hostname belonging to this brand (per `environment_map`) is folded to a single
    sentinel, so the same page fetched from two different environments compares equal.
    """
    cleaned = _clean_url(url)
    if not cleaned:
        return None
    if base_url and not urlsplit(cleaned).scheme:
        cleaned = urljoin(base_url, cleaned)
    parts = urlsplit(cleaned)
    host = _normalize_host(parts.netloc, environment_map=environment_map)
    path = _normalize_path(parts.path)
    query = (
        _normalize_query(parts.query, allowed_keys=allowed_query_keys) if include_query else ""
    )
    scheme = parts.scheme.lower()
    if query:
        return f"{scheme}://{host}{path}?{query}" if host else f"{path}?{query}"
    return f"{scheme}://{host}{path}" if host else path


def urls_match(
    expected: str | None,
    actual: str | None,
    *,
    environment_map: EnvironmentMap | None = None,
    base_url: str | None = None,
    include_query: bool = True,
    allowed_query_keys: Sequence[str] | None = None,
) -> bool:
    expected_norm = comparable_url(
        expected,
        environment_map=environment_map,
        base_url=base_url,
        include_query=include_query,
        allowed_query_keys=allowed_query_keys,
    )
    actual_norm = comparable_url(
        actual,
        environment_map=environment_map,
        base_url=base_url,
        include_query=include_query,
        allowed_query_keys=allowed_query_keys,
    )
    return bool(expected_norm and actual_norm and expected_norm == actual_norm)


def redirect_target_changed(
    original_url: str | None,
    final_url: str | None,
    *,
    environment_map: EnvironmentMap | None = None,
    include_query: bool = True,
    allowed_query_keys: Sequence[str] | None = None,
) -> bool:
    """True if a fetch ended up somewhere other than where it was pointed."""
    if not original_url or not final_url:
        return False
    return not urls_match(
        original_url,
        final_url,
        environment_map=environment_map,
        include_query=include_query,
        allowed_query_keys=allowed_query_keys,
    )
