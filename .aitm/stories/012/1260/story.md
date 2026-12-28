---
{
  "blocked-by": [
    1243,
    1402
  ],
  "blocking": [
    1267
  ],
  "children": [
    1261,
    1262,
    1263,
    1264,
    1265,
    1266
  ],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/delivery-checklist.md",
    "plan/release.md",
    "plan/reviews/release.md"
  ],
  "id": 1260,
  "issue": "https://github.com/kburson/aitm/issues/1260",
  "kind": "epic",
  "origin": ".aitm/stories/000/1/plan/2026-12-19-1-installation.md",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "plan",
  "title": "[Epic] M03 · Select verified private releases per project",
  "trips": []
}
---

# [Epic] M03 · Select verified private releases per project

[Issue](https://github.com/kburson/aitm/issues/1260)

Parent #1 · P2 · Rank 350 · Epic · 24 agent-hours

Requires #1243. Owner authorized M03 after #1243 and #1171 completed. Native self-adoption verification in #1402 is required before Dev.

## Release acceptance

- [ ] Run two worktrees and a second project on two builds. Reject an untrusted artifact and leave both pins intact.
- [ ] Deliver all 6 child stories and verify the installed release outside the checkout.
- [ ] Prove recovery and retain the private evidence package required by the plan.

## Ordered scope

- M03.1 · Resolve the committed release manifest (4h)
- M03.2 · Verify private release bundles before extraction (4h)
- M03.3 · Install side by side with atomic recovery (4h)
- M03.4 · Dispatch the matching binary from a minimal launcher (4h)
- M03.5 · Explain missing versions and require acquisition consent (4h)
- M03.6 · Prove release parity across entry points (4h)

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/design/2026-12-19-1-installation-design.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-installation.md) · [Delivery index](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-delivery-index.md)

Delivery status · Planning · [Prior review](plan/reviews/release.md). Native delivery required. Refresh plan and review after #1402. No manual exception.

## Child issues

- [#1261](https://github.com/kburson/aitm/issues/1261) · M03.1 · Resolve the committed release manifest
- [#1262](https://github.com/kburson/aitm/issues/1262) · M03.2 · Verify private release bundles before extraction
- [#1263](https://github.com/kburson/aitm/issues/1263) · M03.3 · Install side by side with atomic recovery
- [#1264](https://github.com/kburson/aitm/issues/1264) · M03.4 · Dispatch the matching binary from a minimal launcher
- [#1265](https://github.com/kburson/aitm/issues/1265) · M03.5 · Explain missing versions and require acquisition consent
- [#1266](https://github.com/kburson/aitm/issues/1266) · M03.6 · Prove release parity across entry points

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
  },
  {
    "capability": null,
    "label": "Refine",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "refine",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Ready for Plan",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "ready-for-plan",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Plan",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "plan",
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

