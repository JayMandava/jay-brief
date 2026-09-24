"""A shared requests session and small fetch helpers used by every check."""
from __future__ import annotations

from dataclasses import dataclass, field

import requests

DEFAULT_USER_AGENT = "jay-brief/0.1 (+https://github.com/JayMandava/jay-brief)"
DEFAULT_TIMEOUT = 15


def build_session(*, user_agent: str = DEFAULT_USER_AGENT) -> requests.Session:
    session = requests.Session()
    session.headers.update(
        {
            "User-Agent": user_agent,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        }
    )
    return session


@dataclass
class FetchResult:
    requested_url: str
    final_url: str | None
    status_code: int | None
    redirect_chain: list[str] = field(default_factory=list)
    html: str | None = None
    error: str | None = None


def format_redirect_chain(history: list[requests.Response]) -> list[str]:
    return [f"{resp.status_code} {resp.url}" for resp in history]


def fetch_url_status(
    session: requests.Session, url: str, *, timeout: int = DEFAULT_TIMEOUT
) -> FetchResult:
    """HEAD-first status/redirect check; falls back to GET if HEAD isn't supported."""
    try:
        response = session.head(url, timeout=timeout, allow_redirects=True)
        if response.status_code >= 400 and response.status_code != 405:
            pass
        elif response.status_code == 405:
            response = session.get(url, timeout=timeout, allow_redirects=True, stream=True)
        return FetchResult(
            requested_url=url,
            final_url=response.url,
            status_code=response.status_code,
            redirect_chain=format_redirect_chain(response.history),
        )
    except requests.RequestException as exc:
        return FetchResult(requested_url=url, final_url=None, status_code=None, error=str(exc))


def fetch_html(
    session: requests.Session, url: str, *, timeout: int = DEFAULT_TIMEOUT
) -> FetchResult:
    try:
        response = session.get(url, timeout=timeout, allow_redirects=True)
        return FetchResult(
            requested_url=url,
            final_url=response.url,
            status_code=response.status_code,
            redirect_chain=format_redirect_chain(response.history),
            html=response.text,
        )
    except requests.RequestException as exc:
        return FetchResult(requested_url=url, final_url=None, status_code=None, error=str(exc))
