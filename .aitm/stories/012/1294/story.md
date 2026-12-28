---
{
  "blocked-by": [],
  "blocking": [
    1295
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 1294,
  "issue": "https://github.com/kburson/aitm/issues/1294",
  "kind": "story",
  "origin": ".aitm/stories/000/1/plan/2026-12-19-1-installation.md",
  "parent": 1293,
  "schema": "aitm.story/v1",
  "state": "backlog",
  "title": "M08.1 · Read consistent planning snapshots without checkout",
  "trips": []
}
---

# M08.1 · Read consistent planning snapshots without checkout

[Issue](https://github.com/kburson/aitm/issues/1294)

Parent #1293 · P2 · Rank 10 · M · 4 agent-hours

Requires Parent admission. All new delivery waits for #1243 closeout and the next-wave decision.

**MVP outcome** — Serve two simultaneous release-specific local viewers. Ask about a filtered result and verify the agent sees the identical snapshot without any credentials.

**Implementation area** — Viewer/src/aitm_viewer/local.py and Core read_repository.py

## Acceptance

- [ ] Resolve custom branch and capture revision plus completeness. Race a tip change and reject wrong-store data.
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

