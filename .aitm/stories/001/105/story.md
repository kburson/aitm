---
{
  "blocked-by": [
    104
  ],
  "blocking": [
    106
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "design/design.md",
    "plan/delivery-checklist.md",
    "plan/implementation-plan.md",
    "plan/jit-review.md",
    "plan/jit.md",
    "plan/leaf-planning-review.md",
    "plan/post-ci-source-review.md",
    "plan/pre-push-source-review.md",
    "retro/2026-11-10-ci-verifier.md"
  ],
  "id": 105,
  "issue": "https://github.com/kburson/aitm/issues/105",
  "kind": "story",
  "origin": ".aitm/stories/001/103/plan/implementation-plan.md",
  "parent": 103,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[CI2] Verify canonical PR evidence",
  "trips": []
}
---

# [CI2] Verify canonical PR evidence

[Issue](https://github.com/kburson/aitm/issues/105)

[GitHub issue #105](https://github.com/kburson/aitm/issues/105) · [Parent #103](../103/story.md) · [Parent plan](../103/plan/implementation-plan.md).

Prerequisite [#104](../104/story.md).

Deliver the read-only verifier for the canonical Actions workflow, exact live PR and attempt. Exercise stale base, insufficient identity, wrong workflow and incomplete attempts with real-shape fixtures. Use CI1 and manual readback through its own delivery, then verify the trusted copy. The helper coverage floor is 90%.

Refined forecast **3.5 implementation agent-hours**. Leaf stays in Backlog pending its own design and pickup gates.

The [leaf design](design/design.md) and [implementation plan](plan/implementation-plan.md) passed [independent scoped planning review](plan/leaf-planning-review.md). Verified predecessor delivery, applicable authority and an exact fresh JIT still gate Develop.

Development pickup on `codex/aitm-105-ci-verifier` follows the [reviewed JIT](plan/jit.md) and the verified closure of #104. The story owns the trusted verifier and custody of the unmerged proof.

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

