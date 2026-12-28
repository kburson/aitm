---
{
  "blocked-by": [
    193
  ],
  "blocking": [],
  "children": [],
  "estimate": {
    "agent_hours": 2.25,
    "basis": "effort",
    "phase": "refine",
    "priority": "P1",
    "rationale": null,
    "size": "S",
    "source": null
  },
  "expansions": [],
  "files": [
    "attachments/qualification.json",
    "attachments/qualification.md",
    "attachments/shared-fixtures.json",
    "attachments/timing/checkpoint-8ec148d21a23fd2a546808dd-227.json",
    "design/2026-11-11-227-c01-qualification-design.md",
    "design/reviews/design-review.md",
    "plan/2026-11-11-227-c01-jit.md",
    "plan/2026-11-11-227-c01-qualification.md",
    "plan/reviews/jit-review.md",
    "plan/reviews/plan-review.md",
    "plan/reviews/qualification-review-v1.md",
    "plan/reviews/qualification-review.md",
    "plan/reviews/qualification-revision.md",
    "retro/2026-11-11-227-qualification-signoff.md"
  ],
  "id": 227,
  "issue": "https://github.com/kburson/aitm/issues/227",
  "kind": "story",
  "origin": ".aitm/stories/001/181/plan/2026-11-11-181-slice-c-implementation-plan.md",
  "parent": 181,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#181 C01] Pin producer capabilities and shared acceptance fixtures",
  "trips": []
}
---

# [#181 C01] Pin producer capabilities and shared acceptance fixtures

[Issue](https://github.com/kburson/aitm/issues/227)

Parent #181. Read-only qualification from the [accepted Slice C plan](https://github.com/kburson/aitm/blob/20ae85e8e38fd3417e1ec0acd6e4e9f99b5cb22b/.aitm/stories/001/181/plan/2026-11-11-181-slice-c-implementation-plan.md#c01-freeze-input-and-parity-evidence).

Proposed implementation effort 2.25 agent-hours. Priority P1. Delivered A/B handoff #193 is the prerequisite.

- [ ] Pin delivered source, Core and monitor capability, A/B receipt inventory and existing Project field mappings.
- [ ] Reproduce the exact #181 and #111 fixtures and verify pinned byte digests.
- [ ] Define the shared C03/C05/C06 cases for parallel work, independent clocks, tool inclusion, missing usage and unauthenticated input.
- [ ] Record exact tests, observed outcomes and open upstream dependencies on planning.

This child qualifies evidence without changing product code, metric fields, monitor state or projection authority.

## Reviewed pickup

[Design](design/2026-11-11-227-c01-qualification-design.md)

[Plan](plan/2026-11-11-227-c01-qualification.md) · [JIT](plan/2026-11-11-227-c01-jit.md)

## Qualification

[Evidence](attachments/qualification.md) · [Machine readback](attachments/qualification.json) · [Shared fixtures](attachments/shared-fixtures.json)

[Independent qualification review](plan/reviews/qualification-review.md)

[Qualification sign-off](retro/2026-11-11-227-qualification-signoff.md)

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
{
  "refine": {
    "agent_hours": 2.25,
    "basis": "effort",
    "phase": "refine",
    "priority": "P1",
    "rationale": null,
    "size": "S",
    "source": null
  }
}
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

