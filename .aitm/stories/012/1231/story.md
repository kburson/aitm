---
{
  "blocked-by": [
    1229
  ],
  "blocking": [
    1232
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/delivery-checklist.md",
    "retro/delivery.md"
  ],
  "id": 1231,
  "issue": "https://github.com/kburson/aitm/issues/1231",
  "kind": "story",
  "origin": ".aitm/stories/002/264/story.md",
  "parent": 1230,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#264 D3] Render an atomic private dependency bundle",
  "trips": []
}
---

# [#264 D3] Render an atomic private dependency bundle

[Issue](https://github.com/kburson/aitm/issues/1231)

Parent #1230 · Shared batch component · P3 · 3.75 estimated implementation agent-hours. Depends on #1229.

## Acceptance

Implement the CLI, Mermaid, SVG and audit from the same sorted projection. Verify deterministic Markdown, restricted output, atomic staging and safe failure against an occupied destination.

Use the [accepted #264 design](https://github.com/kburson/aitm/blob/planning/.aitm/stories/002/264/design/dependency-maps.md) and [implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/002/264/plan/dependency-maps-implementation-plan.md) section D3. Record pickup review, tests, exact candidate CI, independent review and trunk delivery. Use the private receipt inbox under #1210. Preserve gaps in timing and cost. No hosting, release or production migration.

## Delivery and signoff · 2026-12-17

[Linked PR #1236](https://github.com/kburson/aitm/pull/1236) merged to trunk at 34bfe4994817853fdcf930a6446b506b505dee48. [Shared checklist, review and explicit replay](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1230/plan/delivery-checklist.md). The D3 renderer at e152e137a stages all three files and refuses occupied destinations. Check hosted Graphviz execution explicitly. The coordinator verified the reviewed tree, 29 successful checks and the final independent CLI PASS. The hosted runner executed all eight CLI tests and the private explicit replay passed 168 tests and 121 subtests.

## Agent Cost

| Scope | Cached input | New input | Output | Effort | Billed |
|---|---|---|---|---|---|
| Shared component | Unknown | Unknown | Unknown | Unknown | Unknown |

The shared batch has one pickup and acknowledgement. Both components use the same worktree, integration, CI and reviews. No independently attributable child receipt was enrolled. Verified child Actual, effort and price are unavailable. Use [#1230 delivery evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1230/retro/delivery.md) once. Enroll distinct assignments and endpoints before pickup if child-level measures are needed.

## Project 24 delivery review

**Actual 0.8819 h** · Partial · Status reconstruction · delivery review only.

Calculation `round(3175 seconds / 3600, 4) = 0.8819 h`. Project 24 Planning at 2026-12-17T17:07:48Z through GitHub closure at 2026-12-17T18:00:43Z. Includes CI, review, pauses and time awaiting closure. Individual owner-only waits could not be isolated. Use only for delivery review. Continuous enrollment and a separate acknowledged endpoint are required for verified delivery. Exclude from estimator training. This overlapping status window is a proxy only. Shared effort, verified child Actual and individual cost remain unallocated. Never add it to #1230 or the epic.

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

