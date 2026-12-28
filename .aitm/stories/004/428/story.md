---
{
  "blocked-by": [
    427
  ],
  "blocking": [
    429,
    432
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/independent-evidence-review.md",
    "attachments/retrospective-receipt.json",
    "attachments/retrospective-results.md",
    "retro/sign-off.md"
  ],
  "id": 428,
  "issue": "https://github.com/kburson/aitm/issues/428",
  "kind": "spike",
  "origin": ".aitm/stories/004/428/story.md",
  "parent": 426,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Spike] Retrieve cost later for an explicitly named session",
  "trips": []
}
---

# [Spike] Retrieve cost later for an explicitly named session

[Issue](https://github.com/kburson/aitm/issues/428)

[GitHub issue #428](https://github.com/kburson/aitm/issues/428)

Research parent: #426.

Start after #427 has recorded its findings.

## Question

Can the orchestrator retrieve usage for an exact existing or closed session later without enrolling it first or keeping a process running?

## Experiment

Use independently bounded sessions with unrelated work outside the target interval. After completion, try documented session fetch, export, or history interfaces. If needed, test a one-shot lookup of evidence for the exact native session identity, without root discovery or polling. Compare immediate and delayed retrieval, including after resume, and test that an ambiguous identity yields a gap. Determine whether the evidence resolves a turn, a marked interval, or only a session total, and which retention or permissions apply.

Deliver replayable evidence and a matrix of what survives, how long it was observed to survive, and whether it can be mapped to an authenticated story boundary.

## Results

[Findings](attachments/retrospective-results.md) · [Sanitized receipt](attachments/retrospective-receipt.json) · [Independent evidence review](attachments/independent-evidence-review.md). · [Sign-off](retro/sign-off.md).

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

