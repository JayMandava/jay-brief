"""jay-brief command-line entry point."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from jay_brief.checks.url_check import CHECK_NAME, run_url_check
from jay_brief.core.paths import safe_output_path, slugify
from jay_brief.core.reporting import write_csv_rows, write_excel_rows, write_json_report
from jay_brief.core.runtime import format_timestamp
from jay_brief.profile import load_profile
from jay_brief.sources import load_url_briefs


def _check_urls(args: argparse.Namespace) -> int:
    profile = load_profile(args.profile)
    briefs = load_url_briefs(args.source)
    rows = run_url_check(profile, briefs, target_environment=args.environment)

    run_slug = f"{slugify(profile.slug)}-{args.environment}-{format_timestamp()}"
    output_dir = Path(args.output_root) / run_slug
    write_json_report(
        safe_output_path(output_dir, "report.json"),
        check=CHECK_NAME,
        rows=rows,
        brand=profile.name,
        environment=args.environment,
    )
    write_csv_rows(safe_output_path(output_dir, "report.csv"), rows)
    write_excel_rows(safe_output_path(output_dir, "report.xlsx"), rows)

    failed = sum(1 for row in rows if not row["passed"])
    print(f"{profile.name}: {len(rows)} checked, {failed} failed. Report: {output_dir}")
    return 1 if failed else 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="jay-brief")
    subparsers = parser.add_subparsers(dest="command", required=True)

    check_urls = subparsers.add_parser(
        "check-urls", help="Verify every URL a brief promises resolves on the target environment."
    )
    check_urls.add_argument("--profile", required=True, help="Path to the brand's profile YAML.")
    check_urls.add_argument("--source", required=True, help="Path to a CSV of expected URLs.")
    check_urls.add_argument(
        "--environment", required=True, help="Environment to fetch against (e.g. staging)."
    )
    check_urls.add_argument("--output-root", default="reports", help="Directory for report runs.")
    check_urls.set_defaults(func=_check_urls)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
