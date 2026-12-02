# Run and develop jay-brief

[Back to jay-brief](README.md)

## Install

```sh
pip install -e ".[dev]"
```

## Quickstart

```sh
jay-brief check-urls \
  --profile examples/brands/northwind.yaml \
  --source examples/sources/northwind_urls.csv \
  --environment staging
```

This checks that every URL in the source CSV resolves cleanly when retargeted to the
`staging` environment defined in the profile, and writes a JSON/CSV/Excel report under
`reports/`.

## How it works

1. A **brief profile** ([profile schema](docs/profile-schema.md)) describes a brand: its hostnames per
   environment, disclaimer text, brand-name typos, card selectors.
2. A **source** file is the brief itself — today a CSV of expected URLs; richer
   Word/Excel deliverable formats land behind the same loader contract.
3. A **check** retargets each brief item to the environment under test, fetches the
   live page, and compares what it finds against what the brief said.
4. A **report** (JSON is the stable, machine-readable one; CSV/Excel are for humans)
   comes out the other end.

## Development

```sh
pip install -e ".[dev]"
ruff check .
pytest
```

Tests never touch the network — `tests/conftest.py` spins up a local HTTP server, and
all example fixtures use `.example` hostnames (RFC 2606).

## License

Apache-2.0
