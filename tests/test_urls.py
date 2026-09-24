
from jay_brief.core.urls import (
    EnvironmentMap,
    comparable_url,
    redirect_target_changed,
    retarget_url,
    urls_match,
)

ENV_MAP = EnvironmentMap(
    environments={
        "production": "www.northwindfinancial.example",
        "staging": "staging.northwindfinancial.example",
    }
)


def test_retarget_url_rewrites_own_host():
    result = retarget_url(
        "https://www.northwindfinancial.example/rewards",
        environment_map=ENV_MAP,
        target_environment="staging",
    )
    assert result == "https://staging.northwindfinancial.example/rewards"


def test_retarget_url_leaves_third_party_host_unchanged():
    result = retarget_url(
        "https://partner-rewards.example/redeem",
        environment_map=ENV_MAP,
        target_environment="staging",
    )
    assert result == "https://partner-rewards.example/redeem"


def test_urls_match_across_environments():
    assert urls_match(
        "https://www.northwindfinancial.example/rewards/",
        "https://staging.northwindfinancial.example/rewards",
        environment_map=ENV_MAP,
    )


def test_urls_match_false_for_different_paths():
    assert not urls_match(
        "https://www.northwindfinancial.example/rewards",
        "https://staging.northwindfinancial.example/support",
        environment_map=ENV_MAP,
    )


def test_comparable_url_sorts_query_params():
    a = comparable_url("https://example.com/page?b=2&a=1")
    b = comparable_url("https://example.com/page?a=1&b=2")
    assert a == b


def test_redirect_target_changed_true_when_hosts_differ_outside_map():
    assert redirect_target_changed(
        "https://staging.northwindfinancial.example/rewards",
        "https://staging.northwindfinancial.example/error-page",
        environment_map=ENV_MAP,
    )


def test_redirect_target_changed_false_across_known_environments():
    assert not redirect_target_changed(
        "https://www.northwindfinancial.example/rewards",
        "https://staging.northwindfinancial.example/rewards",
        environment_map=ENV_MAP,
    )
