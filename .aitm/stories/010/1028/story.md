---
{
  "blocked-by": [],
  "blocking": [],
  "children": [
    1029,
    1030,
    1032
  ],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/implementation.md",
    "retro/delivery.md",
    "retro/first-publication.json",
    "retro/second-publication.json",
    "retro/stale-attempt.json"
  ],
  "id": 1028,
  "issue": "https://github.com/kburson/aitm/issues/1028",
  "kind": "story",
  "origin": ".aitm/stories/010/1028/story.md",
  "parent": null,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[CI] Publish a unified HTML coverage site from Linux trunk",
  "trips": []
}
---

# [CI] Publish a unified HTML coverage site from Linux trunk

[Issue](https://github.com/kburson/aitm/issues/1028)

As an AITM maintainer, I want one Istanbul-style HTML coverage site for Core, Usage and repository tooling so I can find weakly tested files and inspect missed lines and branches after each successful Linux trunk run.

## Hosting recommendation

Use a GitHub Pages project site deployed by GitHub Actions, with the latest successful Linux trunk report at a stable URL. AITM is public. The Pages API returned HTTP 404 and the repository has no recorded Pages deployments, so verify the configuration at implementation. Treat the site as public and publish only report HTML, static assets and provenance for tracked public trunk sources. Keep the exact same report bundle as an Actions artifact for download and recovery.

The verified December 2 HTML snapshot was roughly 35 MiB across Core, Usage, CI tools, board tooling and the dashboard. That is comfortably below the current 1 GB published-site cap. Measure the actual bundle and deployment time before enabling publication. GitHub Pages also documents a ten-minute deployment timeout and a soft monthly bandwidth limit.

- [GitHub Pages publishing source](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
- [Custom Pages deployment workflow](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)
- [Pages limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits)
- [Coverage.py HTML reporting](https://coverage.readthedocs.io/en/latest/commands/cmd_html.html)

## Current AITM evidence

Linux trunk CI already exports Coverage.py JSON for Usage and CI helpers. The dedicated Core CI workflow runs on pull requests and uploads test evidence without a same-commit Core coverage export for trunk. A unified report needs branch-enabled coverage from Core and the agreed tooling scope on the exact same trunk commit as Usage. Reuse existing Linux test selections and coverage adapters where they provide the required data. Record added runner time and where duplicate work was avoided.

- [Latest verified trunk coverage artifact](https://github.com/kburson/aitm/actions/runs/47342555982/artifacts/15847270797)
- [Core CI at the investigated trunk commit](https://github.com/kburson/aitm/blob/9ca0e8df7e165c4e727c1cbf3db594d116d3acbb/.github/workflows/core-ci.yml)
- [Repository CI at the investigated trunk commit](https://github.com/kburson/aitm/blob/9ca0e8df7e165c4e727c1cbf3db594d116d3acbb/.github/workflows/ci.yml)

## Acceptance criteria

- [x] Provide one responsive entry point with Core, Usage and tooling totals and a searchable or sortable per-file index. Show line and branch coverage separately, with covered and total counts. Drill into annotated source showing covered, missed and excluded lines and partial or missed branches. Reuse Coverage.py rendering where it meets the criteria.
- [x] Define the production Python inventory and report scope for each component. Include Core developer tooling, CI helpers, board tooling and the story dashboard where measured, with explicit exclusions and unsupported sources or host-only cases. Distinguish a file with zero measured hits, a file with no branches and missing coverage evidence. Validate file and rollup counts against the machine-readable evidence without double-counting across shards.
- [x] Collect and combine branch-enabled coverage from the exact same Linux trunk SHA. Display the full commit, CI run, timestamp and test scope on the site. Reject missing required suites and mixed or stale source evidence. The reporting workflow must use Linux without depending on the deferred macOS or Windows sweep.
- [x] Automatically build and publish the latest complete report after successful trunk CI. Restrict Pages and OIDC write permissions to the deploy job for trusted trunk evidence. Publish only the generated directory, keep a matching HTML and JSON artifact, and document the stable URL and retry procedure. Keep the last successful site visible if a build or deployment fails and prevent older retries from overwriting a newer report. Report publishing is outside the merge gate.
- [x] Before enabling Pages, verify the proposed public artifact scope, repository permissions and output size. Prove the deployed site loads from its project URL, including assets and drill-down links, on two successive successful trunk SHAs. Exercise failed or incomplete input and stale-run handling. If Pages setup or public exposure is unsuitable, record the specific blocker and ship the verified downloadable HTML artifact as the interim path.

P2. Provisional estimate of 4 active agent-hours for the first delivery slice. During refinement, split same-SHA collection, report generation and Pages deployment into separately deliverable stories if the full scope exceeds that size.

## Delivery slices

- [#1029](https://github.com/kburson/aitm/issues/1029) renders and verifies the exact coverage evidence.
- [#1030](https://github.com/kburson/aitm/issues/1030) collects Linux measurements and verifies the first live Pages report.
- [#1032](https://github.com/kburson/aitm/issues/1032) documents the report and verifies a second trunk commit and stale recovery.

[Implementation plan](plan/implementation.md)

[Delivery and two publication receipts](retro/delivery.md)

<details><summary>State history</summary>

```json
[
  {
    "capability": null,
    "label": "Dev",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "dev",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Review",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "review",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Done",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "done",
    "terminal": true,
    "workflow_id": "aitm-delivery"
  }
]
```
</details>

<details><summary>Estimates</summary>

```json
{}
```
</details>

<details><summary>Guard results</summary>

```json
[]
```
</details>

<details><summary>Expansions</summary>

```json
[]
```
</details>

<details><summary>Trips</summary>

```json
[]
```
</details>

<details><summary>Test receipts</summary>

```json
[]
```
</details>

