import pytest

from jay_brief.checks.url_check import run_url_check
from jay_brief.core.http import build_session
from jay_brief.core.urls import EnvironmentMap
from jay_brief.profile import BriefProfile


def _profile(staging_host: str) -> BriefProfile:
    return BriefProfile(
        schema_version=1,
        name="Northwind Financial",
        slug="northwind",
        environment_map=EnvironmentMap(
            environments={
                "production": "www.northwindfinancial.example",
                "staging": staging_host,
            }
        ),
    )


def test_url_check_passes_for_a_clean_200(local_server):
    local_server.set_routes({"/rewards": (200, None)})
    profile = _profile(local_server.host)
    briefs = [{"expected_url": "http://www.northwindfinancial.example/rewards", "label": "Rewards"}]

    rows = run_url_check(
        profile, briefs, target_environment="staging", session=build_session()
    )

    assert len(rows) == 1
    assert rows[0]["passed"] is True
    assert rows[0]["status_code"] == 200


def test_url_check_fails_on_404(local_server):
    local_server.set_routes({})  # nothing registered -> 404
    profile = _profile(local_server.host)
    briefs = [{"expected_url": "http://www.northwindfinancial.example/missing", "label": ""}]

    rows = run_url_check(
        profile, briefs, target_environment="staging", session=build_session()
    )

    assert rows[0]["passed"] is False
    assert "404" in rows[0]["detail"]


def test_url_check_fails_on_unexpected_redirect_target(local_server):
    local_server.set_routes(
        {
            "/rewards": (302, f"http://{local_server.host}/error-page"),
            "/error-page": (200, None),
        }
    )
    profile = _profile(local_server.host)
    briefs = [{"expected_url": "http://www.northwindfinancial.example/rewards", "label": ""}]

    rows = run_url_check(
        profile, briefs, target_environment="staging", session=build_session()
    )

    assert rows[0]["passed"] is False
    assert "redirect" in rows[0]["detail"]


def test_url_check_rejects_unknown_environment(local_server):
    profile = _profile(local_server.host)
    with pytest.raises(ValueError, match="unknown environment"):
        run_url_check(profile, [], target_environment="preview", session=build_session())
