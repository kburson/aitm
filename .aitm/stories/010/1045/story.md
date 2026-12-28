---
{
  "blocked-by": [],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/agent-cost.json",
    "attachments/baseline-reproduction.json",
    "attachments/core-trusted-ci.json",
    "attachments/coverage-before-after.csv",
    "attachments/coverage-below-80.csv",
    "attachments/coverage-below-80.md",
    "attachments/coverage-publication.json",
    "attachments/integration-audit.md",
    "attachments/integration-dispositions.tsv",
    "attachments/landed-reproduction.json",
    "attachments/measurement-scope.md",
    "attachments/reporting-runner-trusted-ci.json",
    "attachments/reporting-trusted-ci.json",
    "attachments/suite-candidate-inventory.json",
    "attachments/suite-landed-inventory.json",
    "attachments/tia-isolation-inventory.json",
    "attachments/tia-trusted-ci.json",
    "attachments/tooling-trusted-ci.json",
    "attachments/usage-trusted-ci.json",
    "design/coverage-recovery.md",
    "design/reviews/independent-design-check.md",
    "plan/delivery-checklist.md",
    "retro/delivery.md"
  ],
  "id": 1045,
  "issue": "https://github.com/kburson/aitm/issues/1045",
  "kind": "story",
  "origin": ".aitm/stories/010/1045/story.md",
  "parent": null,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "Raise low per-file line and branch coverage above 90%",
  "trips": []
}
---

# Raise low per-file line and branch coverage above 90%

[Issue](https://github.com/kburson/aitm/issues/1045)

Bring both applicable metrics strictly above 90% per file for the 161 files below 80% on either metric at the pinned Linux baseline. Use isolated unit tests for behavior and keep integration tests at external API boundaries. Verify the full automation suite remains within the 8% integration limit.

[Per-file coverage baseline](attachments/coverage-below-80.md) · [Machine-readable counts](attachments/coverage-below-80.csv)

[Integration inventory audit](attachments/integration-audit.md) · [Integration decisions by test](attachments/integration-dispositions.tsv)

[Delivery design](design/coverage-recovery.md) · [Delivery checklist](plan/delivery-checklist.md)

[Linked PR #1051](https://github.com/kburson/aitm/pull/1051) · [Delivery retrospective and Agent Cost](retro/delivery.md) · [Per-file before-and-after evidence](attachments/coverage-before-after.csv) · [Final suite inventory](attachments/suite-landed-inventory.json)

<details><summary>State history</summary>

```json
[
  {
    "capability": null,
    "label": "Backlog",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "backlog",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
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

