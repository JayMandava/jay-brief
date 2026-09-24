# jay-brief

Validate a live, rendered page against the marketing brief that specified it.

Content and SEO teams hand off briefs — a Word doc, an Excel sheet, a CMS export —
that say what a page should say: its URL, its headline, its schema markup, its
disclaimer text, where it should appear on a homepage or category page. What ships
often drifts from that brief in small, easy-to-miss ways: a redirect that lands
somewhere else, a disclaimer that got trimmed, a card that never made it onto the
homepage. jay-brief closes that gap by diffing the brief against the rendered page
and reporting exactly where they disagree.

It's brand-agnostic: everything specific to your site (hostnames per environment,
disclaimer text, brand-name typos to watch for, your CMS's card markup) lives in a
small profile file, not in code.

## Status

Early — v0.1 ships one check (URL availability and redirect validation) end to end,
against a synthetic example brand. More checks (schema/structured-data, breadcrumbs,
homepage/category placement, image alt text) are on the roadmap; see
[`docs/profile-schema.md`](docs/profile-schema.md) for the brand configuration model
they'll all build on.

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

1. A **brief profile** (`docs/profile-schema.md`) describes a brand: its hostnames per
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
