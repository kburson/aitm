---
{
  "blocked-by": [
    1280
  ],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 1281,
  "issue": "https://github.com/kburson/aitm/issues/1281",
  "kind": "story",
  "origin": ".aitm/stories/000/1/plan/2026-12-19-1-installation.md",
  "parent": 1274,
  "schema": "aitm.story/v1",
  "state": "backlog",
  "title": "M05.7 · Verify shared planning protection before writes",
  "trips": []
}
---

# M05.7 · Verify shared planning protection before writes

[Issue](https://github.com/kburson/aitm/issues/1281)

Parent #1274 · P2 · Rank 70 · M · 4 agent-hours

Requires #1280. All new delivery waits for #1243 closeout and the next-wave decision.

**MVP outcome** — Complete a local story into its parent then default with no network. Show the board through Core reads. Deny a hosted requirement without evidence.

**Implementation area** — store/remote.py and cli/doctor.py

## Acceptance

- [ ] Verify remote identity and enforceable protection using a controlled refusal test on disposable resources. Refuse missing, stale or inconclusive authority. Local-only operation stays independent.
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

