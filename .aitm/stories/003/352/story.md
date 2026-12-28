---
{
  "blocked-by": [],
  "blocking": [
    354
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/2026-11-16-352-selection-probe.json",
    "attachments/timing/2026-11-16-spike-review-352.json",
    "plan/2026-11-16-352-findings.md",
    "plan/closure-receipt.json",
    "plan/reviews/2026-11-16-352-independent-findings-review-round-1.md",
    "plan/reviews/2026-11-16-352-independent-findings-review.md",
    "retro/2026-11-16-352-spike-delivery.md"
  ],
  "id": 352,
  "issue": "https://github.com/kburson/aitm/issues/352",
  "kind": "spike",
  "origin": ".aitm/stories/001/133/plan/2026-11-16-133-decomposition.md",
  "parent": 351,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Spike] Name the condition that blocks local test selection",
  "trips": []
}
---

# [Spike] Name the condition that blocks local test selection

[Issue](https://github.com/kburson/aitm/issues/352)

[GitHub issue #352](https://github.com/kburson/aitm/issues/352) · [Parent #351](../351/story.md) · [Decomposition](../../001/133/plan/2026-11-16-133-decomposition.md)

Project 24 Rank 440. Priority P2. Size S.

Question: on current trunk, what single condition prevents a local plan from naming the tests for one uncommitted production edit?

Known observations to test: `python -m tools.ci.tia.local --plan` returns unavailable, and `tools/ci/path_map.py` selects from committed trees, so an uncommitted edit is invisible. Name the blocking condition and the smallest investigation result that lets a later story name those tests.

## Bound

This is research for #351. Write the finding. Production code, the hosted path map, and CI stay unchanged.

Read #143, #267, #339, `tools/ci/tia/local.py`, and `tools/ci/path_map.py`.

## Handoff

#354 implements the accepted finding. It stays blocked until this receipt is accepted.

## Spike pickup

[Investigation plan](../351/plan/2026-11-16-351-local-tia-spike-plan.md) · [Plan SAR passed](../351/plan/reviews/2026-11-16-351-spike-plan-sar.md).

[Findings](plan/2026-11-16-352-findings.md) · [Machine receipt](attachments/2026-11-16-352-selection-probe.json).

[Independent review accepted](plan/reviews/2026-11-16-352-independent-findings-review.md) · [Signed retrospective](retro/2026-11-16-352-spike-delivery.md).

GitHub closed this spike as Completed. Project 24 shows Done with Delivered disposition. [Verified closure receipt](plan/closure-receipt.json).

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
    "label": "Refine",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "refine",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Ready for Plan",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "ready-for-plan",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Plan",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "plan",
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

