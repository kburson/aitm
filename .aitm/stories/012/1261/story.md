---
{
  "blocked-by": [],
  "blocking": [
    1262
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 1261,
  "issue": "https://github.com/kburson/aitm/issues/1261",
  "kind": "story",
  "origin": ".aitm/stories/000/1/plan/2026-12-19-1-installation.md",
  "parent": 1260,
  "schema": "aitm.story/v1",
  "state": "backlog",
  "title": "M03.1 · Resolve the committed release manifest",
  "trips": []
}
---

# M03.1 · Resolve the committed release manifest

[Issue](https://github.com/kburson/aitm/issues/1261)

Parent #1260 · P2 · Rank 10 · M · 4 agent-hours

Requires Parent admission. All new delivery waits for #1243 closeout and the next-wave decision.

**MVP outcome** — Run two worktrees and a second project on two builds. Reject an untrusted artifact and leave both pins intact.

**Implementation area** — store/installation.py and new releases/manifest.py

## Acceptance

- [ ] Resolve exact release and schema through registered default ref or confirmed clone. Bind a stable repository registration ID across worktrees. Test local-only authority at its committed ref without a remote or network. Reject ambiguous roots, stale tips and edits.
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

