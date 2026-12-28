---
{
  "blocked-by": [
    1335
  ],
  "blocking": [
    1337
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 1336,
  "issue": "https://github.com/kburson/aitm/issues/1336",
  "kind": "story",
  "origin": ".aitm/stories/000/1/plan/2026-12-19-1-installation.md",
  "parent": 1331,
  "schema": "aitm.story/v1",
  "state": "backlog",
  "title": "M14.5 · Support named collaboration and waiting reviewers",
  "trips": []
}
---

# M14.5 · Support named collaboration and waiting reviewers

[Issue](https://github.com/kburson/aitm/issues/1336)

Parent #1331 · P3 · Rank 50 · M · 4 agent-hours

Requires #1335. All new delivery waits for #1243 closeout and the next-wave decision.

**MVP outcome** — Use one provider alone, introduce another through conversation, request a review and replay an unattended tie without weakening XPR.

**Implementation area** — collaboration/session.py and cli/review_turns.py

## Acceptance

- [ ] Use engaging agent as primary unless asked to wait or review. Ask when only one known and unnamed. Respect explicit targets, bound consent and expiry. Test handoff with no grant transfer.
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

