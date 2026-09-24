import json
from pathlib import Path

import yaml

from jay_brief.cli import main


def _write_profile(path: Path, staging_host: str) -> None:
    path.write_text(
        yaml.safe_dump(
            {
                "schema_version": 1,
                "name": "Northwind Financial",
                "slug": "northwind",
                "environments": {
                    "production": "www.northwindfinancial.example",
                    "staging": staging_host,
                },
            }
        )
    )


def _write_source(path: Path) -> None:
    path.write_text(
        "expected_url,label\n"
        "http://www.northwindfinancial.example/rewards,Rewards\n"
    )


def test_check_urls_end_to_end(tmp_path, local_server, capsys):
    local_server.set_routes({"/rewards": (200, None)})

    profile_path = tmp_path / "northwind.yaml"
    source_path = tmp_path / "urls.csv"
    output_root = tmp_path / "reports"
    _write_profile(profile_path, local_server.host)
    _write_source(source_path)

    exit_code = main(
        [
            "check-urls",
            "--profile",
            str(profile_path),
            "--source",
            str(source_path),
            "--environment",
            "staging",
            "--output-root",
            str(output_root),
        ]
    )

    assert exit_code == 0
    run_dirs = list(output_root.iterdir())
    assert len(run_dirs) == 1

    report = json.loads((run_dirs[0] / "report.json").read_text())
    assert report["check"] == "url_availability"
    assert report["row_count"] == 1
    assert report["failed"] == 0
    assert (run_dirs[0] / "report.csv").exists()
    assert (run_dirs[0] / "report.xlsx").exists()

    out = capsys.readouterr().out
    assert "1 checked, 0 failed" in out


def test_check_urls_exit_code_reflects_failures(tmp_path, local_server):
    local_server.set_routes({})  # everything 404s

    profile_path = tmp_path / "northwind.yaml"
    source_path = tmp_path / "urls.csv"
    _write_profile(profile_path, local_server.host)
    _write_source(source_path)

    exit_code = main(
        [
            "check-urls",
            "--profile",
            str(profile_path),
            "--source",
            str(source_path),
            "--environment",
            "staging",
            "--output-root",
            str(tmp_path / "reports"),
        ]
    )

    assert exit_code == 1
