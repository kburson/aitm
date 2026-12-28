---
{
  "blocked-by": [
    645
  ],
  "blocking": [
    658,
    661,
    663,
    665,
    679,
    685,
    687,
    688,
    690,
    691,
    692,
    695,
    755
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/pickup.md",
    "plan/source-review.md",
    "retro/delivery.md",
    "retro/trusted-verifier.json"
  ],
  "id": 647,
  "issue": "https://github.com/kburson/aitm/issues/647",
  "kind": "story",
  "origin": ".aitm/stories/006/647/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters C03] Guard native filesystem, SQLite and process ownership",
  "trips": []
}
---

# [External adapters C03] Guard native filesystem, SQLite and process ownership

[Issue](https://github.com/kburson/aitm/issues/647)

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/647)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · Controls
**Estimate** · 4 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · C02

## Scope

Extend the ownership check to native IO, sqlite and process launch, with explicit adapter symbols and typed composition sites.

Primary locations: tools/ci, packages/aitm-core, packages/aitm-usage.

## Acceptance

- [ ] Reject tests for raw sqlite connect, subprocess aliases and representative pathlib state writes outside an allowed boundary. Assert production cannot select replay, fakes or incompatible weaker runtimes. Keep existing exceptions individually tracked.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Scoped pickup](plan/pickup.md).

[Trunk PR #708](https://github.com/kburson/aitm/pull/708).

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T03:22:09Z` and the exact landed tree.

<details><summary>State history</summary>

```json
[
  {
    "capability": null,
    "label": "Dev",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "dev",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Review",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "review",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Done",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "done",
    "terminal": true,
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

