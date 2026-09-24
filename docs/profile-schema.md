# Brief profile schema (v1)

A brief profile is the one file that teaches jay-brief about a specific brand: its
hostnames across environments, its disclaimer text, its own name's common typos, and
the DOM hints its content cards use. Every check reads from a profile instead of
having any brand knowledge hardcoded.

See `examples/brands/northwind.yaml` for a complete, working example against a
fictional brand.

## Fields

| Field | Required | Type | Description |
|---|---|---|---|
| `schema_version` | yes | integer | Must be `1`. |
| `name` | yes | string | Display name for the brand. |
| `slug` | no | string | Short identifier used in report paths. Derived from `name` if omitted. |
| `environments` | yes | mapping | Environment name -> hostname. Must include every environment a check will target. |
| `disclaimers` | no | list of strings | Expected disclaimer copy, for checks that verify legal/compliance text. |
| `brand_name.correct` | no | string | The correctly spelled brand name. |
| `brand_name.common_typos` | no | list of strings | Misspellings to flag if they appear in rendered content. |
| `card_selectors` | no | list of strings | CSS class-name fragments that identify a content card/tile/module in this brand's markup. |
| `allowed_external_domains` | no | list of strings | Third-party domains (partners, embeds) that should not be flagged as unexpected external links. |

## Example

```yaml
schema_version: 1
name: Northwind Financial
slug: northwind

environments:
  production: www.northwindfinancial.example
  staging: staging.northwindfinancial.example

disclaimers:
  - "This article is for general informational purposes and is not financial advice."

brand_name:
  correct: Northwind
  common_typos:
    - Northwynd
    - North Wind

card_selectors:
  - card
  - tile
  - promo

allowed_external_domains:
  - partner-rewards.example
```

## Adding an environment

Any URL a brief refers to on one of the hostnames in `environments` is treated as
"this brand's own page" and can be retargeted to any other environment for fetching
(see `jay_brief.core.urls.retarget_url`). URLs on other hosts (CDNs, partners, social
platforms) are left untouched.

## Versioning

`schema_version` exists so a profile written today keeps working if the schema grows a
field later. A loader that doesn't recognize a version should fail loudly rather than
silently ignore fields it doesn't understand — see `jay_brief.profile.load_profile`.
