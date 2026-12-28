---
{
  "blocked-by": [
    1260
  ],
  "blocking": [
    1274,
    1319,
    1331
  ],
  "children": [
    1268,
    1269,
    1270,
    1271,
    1272,
    1273
  ],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 1267,
  "issue": "https://github.com/kburson/aitm/issues/1267",
  "kind": "epic",
  "origin": ".aitm/stories/000/1/plan/2026-12-19-1-installation.md",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "backlog",
  "title": "[Epic] M04 · Bootstrap a configured clone through any supported agent",
  "trips": []
}
---

# [Epic] M04 · Bootstrap a configured clone through any supported agent

[Issue](https://github.com/kburson/aitm/issues/1267)

Parent #1 · P2 · Rank 360 · Epic · 24 agent-hours

Requires #1260. All new delivery waits for #1243 closeout and the next-wave decision.

## Release acceptance

- [ ] Open a clean clone with no tools. Discover instructions, request consent and run hooks with the pinned release. No CLI knowledge required. Restore customized files after a failed setup.
- [ ] Deliver all 6 child stories and verify the installed release outside the checkout.
- [ ] Prove recovery and retain the private evidence package required by the plan.

## Ordered scope

- M04.1 · Ship immutable configuration templates (4h)
- M04.2 · Select one committed project layout (4h)
- M04.3 · Initialize tracked configuration without overwriting work (4h)
- M04.4 · Maintain agent discovery references (4h)
- M04.5 · Bind hooks safely in a fresh clone (4h)
- M04.6 · Preview reset and restore user settings (4h)

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/design/2026-12-19-1-installation-design.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-installation.md) · [Delivery index](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-delivery-index.md)

Roadmap documents accepted by Claude Opus 5.5. Backlog only. No pickup or live change approved.

## Child issues

- [#1268](https://github.com/kburson/aitm/issues/1268) · M04.1 · Ship immutable configuration templates
- [#1269](https://github.com/kburson/aitm/issues/1269) · M04.2 · Select one committed project layout
- [#1270](https://github.com/kburson/aitm/issues/1270) · M04.3 · Initialize tracked configuration without overwriting work
- [#1271](https://github.com/kburson/aitm/issues/1271) · M04.4 · Maintain agent discovery references
- [#1272](https://github.com/kburson/aitm/issues/1272) · M04.5 · Bind hooks safely in a fresh clone
- [#1273](https://github.com/kburson/aitm/issues/1273) · M04.6 · Preview reset and restore user settings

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

