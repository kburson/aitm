---
{
  "blocked-by": [
    1264
  ],
  "blocking": [
    1266
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 1265,
  "issue": "https://github.com/kburson/aitm/issues/1265",
  "kind": "story",
  "origin": ".aitm/stories/000/1/plan/2026-12-19-1-installation.md",
  "parent": 1260,
  "schema": "aitm.story/v1",
  "state": "backlog",
  "title": "M03.5 · Explain missing versions and require acquisition consent",
  "trips": []
}
---

# M03.5 · Explain missing versions and require acquisition consent

[Issue](https://github.com/kburson/aitm/issues/1265)

Parent #1260 · P2 · Rank 50 · M · 4 agent-hours

Requires #1264. All new delivery waits for #1243 closeout and the next-wave decision.

**MVP outcome** — Run two worktrees and a second project on two builds. Reject an untrusted artifact and leave both pins intact.

**Implementation area** — launcher diagnostics and releases/install.py

## Acceptance

- [ ] On first install require owner confirmation of distribution and publisher out of band. Exercise confirmation, refusal and rejection of checkout-supplied trust. Test absent, older, newer and mixed inventory. Offer upgrade assessment only if newer exists. Decline yields zero fetches. Revalidate after authorized installation.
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

