# jay-brief

**Did the URLs in the brief actually ship?**

Give jay-brief a CSV of expected URLs and a site profile. It checks the
chosen environment for broken links and redirects, then writes a report you
can review or feed into another tool.

For example, if the brief says a sale page should go live at `/summer-sale`,
the check can show that it redirects somewhere else instead.

[Run it locally](DEVELOPMENT.md#quickstart) · [Configure a site](docs/profile-schema.md) · [Apache 2.0](LICENSE)

This first version checks URL availability and redirects. It does not verify
page copy, structured data, card placement, or image alt text yet. The sample
Northwind profile uses placeholder hosts; swap in your own before running it
against a real site.
