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
    "plan/reviews/grok-099c870e5.md",
    "plan/reviews/grok-49ba0e9f0.md",
    "plan/reviews/grok-52e194545.md",
    "plan/reviews/grok-5728c3ba0.md",
    "plan/reviews/grok-7ff1b0f07.md",
    "plan/reviews/grok-c11b380ca.md",
    "plan/reviews/grok-d71edeba5.md",
    "plan/reviews/source.md",
    "retro/agent-cost.md",
    "retro/delivery.md",
    "retro/pr-checks.json",
    "retro/project24.txt",
    "retro/qualification.json",
    "retro/verified-pr.json"
  ],
  "id": 1246,
  "issue": "https://github.com/kburson/aitm/issues/1246",
  "kind": "story",
  "origin": ".aitm/stories/012/1243/story.md",
  "parent": 1243,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Adoption] Connect governed GitHub housekeeping and external drift detection",
  "trips": []
}
---

# [Adoption] Connect governed GitHub housekeeping and external drift detection

[Issue](https://github.com/kburson/aitm/issues/1246)

Parent #1243 · P1 · Rank 30 · XL · Preliminary 12 implementation agent-hours. Prioritize before the next delivery wave.

Connect installed Core to live GitHub observations and narrowly authorized housekeeping operations for kburson/aitm and Project 24.

Blocked by #1244.

## Acceptance criteria

- [x] Bind actor, repository, issue, project, item and field identities. Exercise complete pagination, conditional changes, lost replies, stale versions and manual fallback.
- [x] Compare the last confirmed baseline with planning and GitHub. Warn and offer restore, adopt or defer. Require explicit authorization, fresh comparison and readback. Never infer completion from external closure.
- [x] Prove approved live reads and safe reconciliation on isolated resources. Keep governed PR operations behind #1176 and do not broaden the disposable host.
- [x] Fence existing Blocked-By automation during ownership transfer. Preserve both sides of a discrepancy until a scoped operator decision.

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

