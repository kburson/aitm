---
{
  "blocked-by": [
    669,
    670,
    671
  ],
  "blocking": [
    696
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/graphql-same-account-evidence.md",
    "plan/source-review.md",
    "retro/delivery.md",
    "retro/trusted-verifier.json"
  ],
  "id": 676,
  "issue": "https://github.com/kburson/aitm/issues/676",
  "kind": "story",
  "origin": ".aitm/stories/006/676/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters H10] Qualify authenticated GraphQL board operations",
  "trips": []
}
---

# [External adapters H10] Qualify authenticated GraphQL board operations

[Issue](https://github.com/kburson/aitm/issues/676)

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/676)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · GitHub GraphQL live
**Estimate** · 4 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · H03, H04, H05

## Scope

Use the existing account’s authenticated GitHub CLI with approved disposable repository, issue, field and branch fixtures for cursor queries and supported mutation families.

Primary locations: tools/board_sync GitHub adapter and dedicated qualification entry point.

## Acceptance

- [x] Check real cursor and nested behavior, mutation readback, stale mapping and cleanup. Block on missing approval, fixtures or required capability. Create no live issues or PRs.
- [x] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [x] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

## Qualification

The exact candidate passed the live GraphQL probe under the existing account. The witness verified cursor behavior, field and dependency changes, and the expected-head branch mutation with a compensating commit restoring the original bytes. [Live qualification receipt](plan/graphql-same-account-evidence.md).

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T23:45:20Z` and the exact landed tree.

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

