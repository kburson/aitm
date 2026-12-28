---
{
  "blocked-by": [
    1328
  ],
  "blocking": [
    1330
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 1329,
  "issue": "https://github.com/kburson/aitm/issues/1329",
  "kind": "story",
  "origin": ".aitm/stories/000/1/plan/2026-12-19-1-installation.md",
  "parent": 1325,
  "schema": "aitm.story/v1",
  "state": "backlog",
  "title": "M13.4 · Resume incremental validation across competing changes",
  "trips": []
}
---

# M13.4 · Resume incremental validation across competing changes

[Issue](https://github.com/kburson/aitm/issues/1329)

Parent #1325 · P3 · Rank 40 · M · 4 agent-hours

Requires #1328. All new delivery waits for #1243 closeout and the next-wave decision.

**MVP outcome** — Exercise a changed runner during Dev, a removed state and two successive policy changes. Carry forward unrelated proof and explain every hold.

**Implementation area** — store/gate.py and store/reconcile.py

## Acceptance

- [ ] Recheck before advancement, invalidate stale approvals and checkpoints on a second adoption or revert. Race an active writer and restart safely.
- [ ] Demonstrate success and refusal with focused regression tests. Verify replay or recovery for durable changes.
- [ ] Update operator guidance, pass required CI and independent review, and retain delivery and effort evidence.

Re-estimate at pickup. Split before exceeding four agent-hours.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/design/2026-12-19-1-installation-design.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-installation.md) · [Delivery index](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-delivery-index.md)

Roadmap documents accepted by Claude Opus 5.5. Backlog only. No pickup or live change approved.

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

