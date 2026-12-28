---
{
  "blocked-by": [
    1268
  ],
  "blocking": [
    1270
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 1269,
  "issue": "https://github.com/kburson/aitm/issues/1269",
  "kind": "story",
  "origin": ".aitm/stories/000/1/plan/2026-12-19-1-installation.md",
  "parent": 1267,
  "schema": "aitm.story/v1",
  "state": "backlog",
  "title": "M04.2 · Select one committed project layout",
  "trips": []
}
---

# M04.2 · Select one committed project layout

[Issue](https://github.com/kburson/aitm/issues/1269)

Parent #1267 · P2 · Rank 20 · M · 4 agent-hours

Requires #1268. All new delivery waits for #1243 closeout and the next-wave decision.

**MVP outcome** — Open a clean clone with no tools. Discover instructions, request consent and run hooks with the pinned release. No CLI knowledge required. Restore customized files after a failed setup.

**Implementation area** — config.py and machine/profile.py

## Acceptance

- [ ] Read .aitm/user.toml and workflow.toml from one tree. Retain explicit legacy mode. Refuse mixed authority and missing tracked config. Uncommitted edits only affect previews.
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

