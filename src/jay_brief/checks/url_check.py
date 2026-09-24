"""Check: does every URL a brief promises actually resolve, on the expected page?

For each briefed URL: retarget it to the environment under test (production
in the brief -> staging on disk, say), fetch it, and flag anything that
didn't resolve cleanly or landed somewhere other than where it was pointed.
"""
from __future__ import annotations

from typing import Any

import requests

from jay_brief.core.http import DEFAULT_TIMEOUT, FetchResult, build_session, fetch_url_status
from jay_brief.core.urls import redirect_target_changed, retarget_url
from jay_brief.profile import BriefProfile

CHECK_NAME = "url_availability"


def _evaluate(profile: BriefProfile, brief: dict[str, str], result: FetchResult) -> dict[str, Any]:
    row: dict[str, Any] = {
        "label": brief.get("label") or "",
        "expected_url": brief["expected_url"],
        "requested_url": result.requested_url,
        "final_url": result.final_url,
        "status_code": result.status_code,
        "redirect_chain": " -> ".join(result.redirect_chain) if result.redirect_chain else "",
    }
    if result.error:
        row["passed"] = False
        row["detail"] = f"request failed: {result.error}"
        return row

    if result.status_code is None or result.status_code >= 400:
        row["passed"] = False
        row["detail"] = f"unexpected status {result.status_code}"
        return row

    unexpected_redirect = redirect_target_changed(
        result.requested_url,
        result.final_url,
        environment_map=profile.environment_map,
    )
    if unexpected_redirect:
        row["passed"] = False
        row["detail"] = "redirected to an unexpected URL"
        return row

    row["passed"] = True
    row["detail"] = ""
    return row


def run_url_check(
    profile: BriefProfile,
    briefs: list[dict[str, str]],
    *,
    target_environment: str,
    session: requests.Session | None = None,
    timeout: int = DEFAULT_TIMEOUT,
) -> list[dict[str, Any]]:
    if target_environment not in profile.environments:
        known = ", ".join(sorted(profile.environments))
        raise ValueError(f"unknown environment '{target_environment}' (known: {known})")

    session = session or build_session()
    rows: list[dict[str, Any]] = []
    for brief in briefs:
        requested_url = retarget_url(
            brief["expected_url"],
            environment_map=profile.environment_map,
            target_environment=target_environment,
        )
        result = fetch_url_status(session, requested_url, timeout=timeout)
        rows.append(_evaluate(profile, brief, result))
    return rows
