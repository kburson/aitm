---
{
  "blocked-by": [],
  "blocking": [
    355
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/2026-11-16-353-process-probe.json",
    "attachments/timing/2026-11-16-spike-review-353.json",
    "plan/2026-11-16-353-findings.md",
    "plan/closure-receipt.json",
    "plan/reviews/2026-11-16-353-independent-findings-review.md",
    "retro/2026-11-16-353-spike-delivery.md"
  ],
  "id": 353,
  "issue": "https://github.com/kburson/aitm/issues/353",
  "kind": "spike",
  "origin": ".aitm/stories/001/133/plan/2026-11-16-133-decomposition.md",
  "parent": 351,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Spike] Find the process boundary for trusted local test observation",
  "trips": []
}
---

# [Spike] Find the process boundary for trusted local test observation

[Issue](https://github.com/kburson/aitm/issues/353)

[GitHub issue #353](https://github.com/kburson/aitm/issues/353) · [Parent #351](../351/story.md) · [Decomposition](../../001/133/plan/2026-11-16-133-decomposition.md)

Project 24 Rank 450. Priority P2. Size S.

Question: why did local test observation share a process with the code under test, and what process boundary does a pre-commit run need before its result can be trusted?

#146 showed a pytest observer sharing a process with the candidate. #267 showed pytest-testmon missing real failures. Explain that boundary and name the condition a later run must meet.

## Bound

This is research for #351. Write the finding. Production code and CI stay unchanged. The boundary is described here. It is implemented by the feature story.

## Handoff

#355 implements the accepted finding together with the report from #354.

## Spike pickup

[Investigation plan](../351/plan/2026-11-16-351-local-tia-spike-plan.md) · [Plan SAR passed](../351/plan/reviews/2026-11-16-351-spike-plan-sar.md).

[Findings](plan/2026-11-16-353-findings.md) · [Machine receipt](attachments/2026-11-16-353-process-probe.json).

[Independent review accepted](plan/reviews/2026-11-16-353-independent-findings-review.md) · [Signed retrospective](retro/2026-11-16-353-spike-delivery.md).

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

