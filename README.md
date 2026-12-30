# Webex API changelog (unofficial)

> **Unofficial.** This project is not affiliated with, endorsed by or supported by Cisco or Webex.
>
> Generated automatically and provided as is, without warranty of any kind. It may be incomplete
> or wrong, and severity labels are automated judgements. The
> [official Webex documentation](https://developer.webex.com/docs) is authoritative.

Our own changelog of the public Webex APIs. Webex publishes its OpenAPI specs in
[webex/webex-openapi-specs](https://github.com/webex/webex-openapi-specs), but
the commit messages there don't say what changed and the official changelog
doesn't cover everything. This repository compares every upstream update with
the previous one and writes down what changed.

**→ [CHANGELOG.md](CHANGELOG.md)**: the last 30 days, plus links to the monthly archive in [`changelog/`](changelog/).

**→ [webhooks/](webhooks/README.md)**: a structured overview of Webex webhooks: what exists, what it
requires and delivers, and which GET requests it can replace. Calling is covered in detail so far.

## What is covered

Every spec in `public-spec/` **except**:

- **Contact Center** (`webex-contact-center.json`)
- **AI Receptionist**: every operation tagged "AI Receptionist…" (this includes the
  knowledge base endpoints) and every path containing `aiReceptionist`

Exclusions are applied before comparing, so they never show up. Change them in
[`config.json`](config.json).

For each upstream update the changelog lists:

- new, removed and deprecated endpoints
- technical changes (parameters, request and response fields, enums, types, security), sorted into
  🔴 breaking, 🟡 may affect clients, and other. The severity comes from [oasdiff](https://github.com/oasdiff/oasdiff)
- documentation text changes (summaries and descriptions) as a word diff, folded away under each area

If an endpoint appears in several spec files (e.g. `/workspaces` in Admin and
Cloud Calling), each change is listed once with "also in …".

## How it works

| Part | What it does |
|---|---|
| `scripts/build_changelog.py` | Fetches the upstream repo, processes each new upstream commit with `oasdiff` plus a description comparison, writes one JSON file per commit to `data/entries/` and renders the Markdown |
| `data/state.json` | The last upstream commit processed |
| `data/entries/YYYY/*.json` | Structured changes, one file per upstream commit. Use these for your own tooling |
| `.github/workflows/changelog.yml` | Runs every 6 hours (and on demand) and commits any new changes |

No AI or API keys are involved. The run is deterministic and only needs public data.

## Running locally

```sh
brew install oasdiff                       # once
python3 scripts/build_changelog.py         # process new upstream commits
python3 scripts/build_changelog.py --render-only   # only regenerate Markdown
python3 scripts/build_changelog.py --rebuild       # start again from the baseline
```

Python 3.10+ with only the standard library.

## Running on GitHub

The workflow runs on its own. To run it by hand, go to **Actions → Update Webex
API changelog → Run workflow**. Tick *rebuild* to regenerate everything, e.g.
after changing `config.json` or the script.

Note: GitHub pauses scheduled workflows in repositories with no activity for 60
days. The workflow's own commits count as activity, but if Webex stops
publishing for two months, re-enable the workflow in the Actions tab.

## Source and license

The changelog is derived from the OpenAPI specifications in
[webex/webex-openapi-specs](https://github.com/webex/webex-openapi-specs),
published by Webex (Cisco) under
[Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).

Changes made: the specs are not republished as-is. This project compares
consecutive versions, leaves out Contact Center and AI Receptionist, and
publishes only the differences, with documentation text shortened to
excerpts and shown as word diffs. The changelog files (`CHANGELOG.md`,
`changelog/`, `data/entries/`) are shared under the same CC BY 4.0 license.

Webex and Cisco are trademarks of Cisco Systems, Inc. They are used here
only to describe what this changelog covers.
