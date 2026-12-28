---
{
  "blocked-by": [
    1309
  ],
  "blocking": [
    1311
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 1310,
  "issue": "https://github.com/kburson/aitm/issues/1310",
  "kind": "story",
  "origin": ".aitm/stories/000/1/plan/2026-12-19-1-installation.md",
  "parent": 1305,
  "schema": "aitm.story/v1",
  "state": "backlog",
  "title": "M10.5 · Credit qualifying prior reviews only",
  "trips": []
}
---

# M10.5 · Credit qualifying prior reviews only

[Issue](https://github.com/kburson/aitm/issues/1310)

Parent #1305 · P3 · Rank 50 · M · 4 agent-hours

Requires #1309. All new delivery waits for #1243 closeout and the next-wave decision.

**MVP outcome** — Import a closed issue and active PR twice. Preserve dates and blanks. Accept a valid prior review and block a stale approval.

**Implementation area** — reviews/acceptance.py and cli/review_import.py

## Acceptance

- [ ] Compare exact current scope, actor, independence, required assurance level, resolved findings and approval. Reject missing or insufficient assurance. Require fresh review on changed work and all post-adoption delivery proofs.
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

