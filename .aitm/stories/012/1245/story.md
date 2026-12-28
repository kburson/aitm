---
{
  "blocked-by": [
    1244
  ],
  "blocking": [
    1248
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/reviews/grok-7438cdd71.md",
    "plan/reviews/grok-f612ec118.md",
    "plan/reviews/source.md",
    "retro/agent-cost.md",
    "retro/delivery.md",
    "retro/pr-checks.json",
    "retro/qualification.json",
    "retro/rehearsal.json",
    "retro/verified-pr.json"
  ],
  "id": 1245,
  "issue": "https://github.com/kburson/aitm/issues/1245",
  "kind": "story",
  "origin": ".aitm/stories/012/1243/story.md",
  "parent": 1243,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Adoption] Reconcile legacy planning history and rehearse migration",
  "trips": []
}
---

# [Adoption] Reconcile legacy planning history and rehearse migration

[Issue](https://github.com/kburson/aitm/issues/1245)

Parent #1243 · P1 · Rank 20 · XL · Preliminary 10 implementation agent-hours. Prioritize before the next delivery wave.

Prepare a reproducible, reversible adoption of the planning branch using the qualified build.

Blocked by #1244.

## Acceptance criteria

- [x] Refresh the exact-tip inventory. Reconcile cutover and issuance findings separately against original evidence, including new bootstrap events.
- [x] Record unresolved decisions, authorized deviations and provenance. Preserve ambiguous history without inventing approvals, measurements or native completion.
- [x] Rehearse prepare, apply, readback, conflict and recovery in a disposable clone. Regenerate on drift. Keep live planning unchanged during rehearsal.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1243/design/self-adoption.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1243/plan/implementation.md) · [Review history](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1243/plan/reviews/decisions.md)

This is bootstrap planning. Re-estimate before native pickup and respect the configured leaf limit. Production activation requires separate authorization.

[Delivery and signoff](retro/delivery.md) · [Agent Cost](retro/agent-cost.md)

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

