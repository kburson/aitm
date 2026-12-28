---
{
  "blocked-by": [
    646
  ],
  "blocking": [
    647,
    648,
    652,
    653,
    654,
    655,
    656,
    667,
    672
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
  "id": 645,
  "issue": "https://github.com/kburson/aitm/issues/645",
  "kind": "story",
  "origin": ".aitm/stories/006/645/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters C02] Guard new raw Git and GitHub call sites",
  "trips": []
}
---

# [External adapters C02] Guard new raw Git and GitHub call sites

[Issue](https://github.com/kburson/aitm/issues/645)

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/645)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · Controls
**Estimate** · 4 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · C01

## Scope

Add a scoped Python and shell policy check with adapter path/symbol allowlist and exact legacy baseline for Git/gh/HTTP calls.

Primary locations: tools/ci, .github/workflows, tools/board_sync/planning-relay.yml.

## Acceptance

- [ ] Test disguised import aliases and a nested shell call. A moved or new bypass fails, while authorized adapter and runner-bootstrap calls pass.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Pickup](plan/pickup.md) · [Trunk PR #707](https://github.com/kburson/aitm/pull/707).

[Independent review and tree-bound disposition](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T03:06:45Z` and the exact landed tree.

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

