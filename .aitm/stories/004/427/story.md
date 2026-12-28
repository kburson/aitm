---
{
  "blocked-by": [],
  "blocking": [
    428
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/independent-evidence-review.md",
    "attachments/interactive-receipt.json",
    "attachments/interactive-results.md",
    "retro/sign-off.md"
  ],
  "id": 427,
  "issue": "https://github.com/kburson/aitm/issues/427",
  "kind": "spike",
  "origin": ".aitm/stories/004/427/story.md",
  "parent": 426,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Spike] Measure the orchestrator from its existing interactive chat",
  "trips": []
}
---

# [Spike] Measure the orchestrator from its existing interactive chat

[Issue](https://github.com/kburson/aitm/issues/427)

[GitHub issue #427](https://github.com/kburson/aitm/issues/427)

Research parent: #426.

## Question

Can a running orchestrator assign capture to its own existing chat and return the cost of its own story work while remaining interactive?

## Experiment

Use the current interactive orchestration route first. In bounded sessions on Codex, Claude Code, and Grok Build, place an unrelated turn before assignment and perform two assigned turns. Test harness-local self-report or a session-scoped end-of-turn callback. Verify whether the final result-producing turn can settle through a callback or receipt without requiring another model turn. Separate orchestration from any delegated/provider costs. Record whether assignment and reporting require operator intervention, and what fields an interactive session can prove. Leave retrospective lookup and headless launch for later spikes.

Deliver a surface matrix and sanitized evidence showing assignment boundary, own-cost reporting path, and any gap at the final turn.

## Results

[Findings](attachments/interactive-results.md) · [Sanitized receipt](attachments/interactive-receipt.json) · [Independent evidence review](attachments/independent-evidence-review.md). · [Sign-off](retro/sign-off.md).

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

