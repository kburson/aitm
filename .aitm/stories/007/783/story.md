---
{
  "blocked-by": [
    661,
    769
  ],
  "blocking": [
    695
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/source-review.md",
    "retro/delivery.md",
    "retro/trusted-verifier.json"
  ],
  "id": 783,
  "issue": "https://github.com/kburson/aitm/issues/783",
  "kind": "story",
  "origin": ".aitm/stories/007/783/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters F05 follow-up] Route Usage installer input and runtime reads through the filesystem adapter",
  "trips": []
}
---

# [External adapters F05 follow-up] Route Usage installer input and runtime reads through the filesystem adapter

[Issue](https://github.com/kburson/aitm/issues/783)

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/783)

Part of #642 and prerequisite for #695. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 4 active hours
**Delivery target** · One PR directly to `trunk`
**Prerequisites** · #661, #769

## Scope

Route `_open_parent`, `_read_owned`, `_inspect_surface`, and executable checks for the interpreter and verified launcher through the existing selected filesystem adapter. Preserve confined absolute ancestry, root-or-current-user approval, ACL, no-follow and byte/mode/digest refusal. Keep installer policy and service process decisions on fakes. Run the existing native exact interpreter/link/launcher proof.

## Acceptance

- [ ] Retire the exact direct calls in this scope and preserve existing operation behavior and refusal.
- [ ] Exercise the native adapter with named fake successors for any moved policy assertions.
- [ ] Independently review the exact signed candidate and verify landed trunk.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T08:07:13Z` and the exact landed tree.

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

