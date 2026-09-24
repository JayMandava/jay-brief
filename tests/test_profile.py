from pathlib import Path

import pytest

from jay_brief.profile import ProfileError, load_profile

EXAMPLE_PROFILE = Path(__file__).resolve().parents[1] / "examples" / "brands" / "northwind.yaml"


def test_load_profile_reads_the_example_brand():
    profile = load_profile(EXAMPLE_PROFILE)
    assert profile.name == "Northwind Financial"
    assert profile.slug == "northwind"
    assert profile.environments["production"] == "www.northwindfinancial.example"
    assert profile.environments["staging"] == "staging.northwindfinancial.example"
    assert "card" in profile.card_selectors
    assert profile.brand_name_correct == "Northwind"
    assert "Northwynd" in profile.brand_name_typos


def test_load_profile_rejects_wrong_schema_version(tmp_path):
    bad = tmp_path / "bad.yaml"
    bad.write_text("schema_version: 99\nname: Bad\nenvironments:\n  production: a.example\n")
    with pytest.raises(ProfileError, match="schema_version"):
        load_profile(bad)


def test_load_profile_requires_environments(tmp_path):
    bad = tmp_path / "bad.yaml"
    bad.write_text("schema_version: 1\nname: Bad\n")
    with pytest.raises(ProfileError, match="environments"):
        load_profile(bad)
