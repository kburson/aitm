---
{
  "blocked-by": [
    105
  ],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "design/design.md",
    "plan/corrected-source-review.md",
    "plan/delivery-checklist.md",
    "plan/implementation-plan.md",
    "plan/jit-review.md",
    "plan/jit.md",
    "plan/leaf-planning-review.md",
    "plan/post-ci-source-review.md",
    "plan/pre-push-source-review.md",
    "retro/2026-11-10-ci-file-checks.md"
  ],
  "id": 106,
  "issue": "https://github.com/kburson/aitm/issues/106",
  "kind": "story",
  "origin": ".aitm/stories/001/103/plan/implementation-plan.md",
  "parent": 103,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[CI3] Lint repository files and define the TypeScript lane",
  "trips": []
}
---

# [CI3] Lint repository files and define the TypeScript lane

[Issue](https://github.com/kburson/aitm/issues/106)

[GitHub issue #106](https://github.com/kburson/aitm/issues/106) · [Parent #103](../103/story.md) · [Parent plan](../103/plan/implementation-plan.md).

Prerequisite [#105](../105/story.md).

Deliver maintained Markdown, JSON, YAML and workflow checks through CI1 and CI2. Use exact justified fixture exclusions. Document the future TypeScript lane and report the currently absent product package. Verify its own protected delivery and sign-off.

Refined forecast **2.5 implementation agent-hours**. Leaf stays in Backlog pending its own design and pickup gates.

The [leaf design](design/design.md) and [implementation plan](plan/implementation-plan.md) passed [independent scoped planning review](plan/leaf-planning-review.md). Verified predecessor delivery, applicable authority and an exact fresh JIT still gate Develop.

[Delivered verification and signed retrospective](plan/delivery-checklist.md).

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

