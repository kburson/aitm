---
{
  "blocked-by": [
    1283
  ],
  "blocking": [
    1285
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 1284,
  "issue": "https://github.com/kburson/aitm/issues/1284",
  "kind": "story",
  "origin": ".aitm/stories/000/1/plan/2026-12-19-1-installation.md",
  "parent": 1282,
  "schema": "aitm.story/v1",
  "state": "backlog",
  "title": "M06.2 · Build a read-only versioned path resolver",
  "trips": []
}
---

# M06.2 · Build a read-only versioned path resolver

[Issue](https://github.com/kburson/aitm/issues/1284)

Parent #1282 · P2 · Rank 20 · M · 4 agent-hours

Requires #1283. All new delivery waits for #1243 closeout and the next-wave decision.

**MVP outcome** — Read the same old evidence before and after conversion. Interrupt between refs and show write refusal until verified recovery.

**Implementation area** — store/objects.py and evidence.py

## Acceptance

- [ ] Resolve old events and links at original commits. Reject mismatched hashes and mixed write targets.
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

