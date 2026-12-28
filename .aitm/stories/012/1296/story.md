---
{
  "blocked-by": [
    1295
  ],
  "blocking": [
    1297
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 1296,
  "issue": "https://github.com/kburson/aitm/issues/1296",
  "kind": "story",
  "origin": ".aitm/stories/000/1/plan/2026-12-19-1-installation.md",
  "parent": 1293,
  "schema": "aitm.story/v1",
  "state": "backlog",
  "title": "M08.3 · Isolate project browser sessions",
  "trips": []
}
---

# M08.3 · Isolate project browser sessions

[Issue](https://github.com/kburson/aitm/issues/1296)

Parent #1293 · P2 · Rank 30 · M · 4 agent-hours

Requires #1295. All new delivery waits for #1243 closeout and the next-wave decision.

**MVP outcome** — Serve two simultaneous release-specific local viewers. Ask about a filtered result and verify the agent sees the identical snapshot without any credentials.

**Implementation area** — Viewer/src/aitm_viewer/server.py

## Acceptance

- [ ] Bind loopback and scoped sessions. Reject cross-origin, cross-project and write requests. Refuse arbitrary paths and credential material. Test that browser access is limited to the Core snapshot with no filesystem access or exposed credentials. Close stale sessions safely.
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

