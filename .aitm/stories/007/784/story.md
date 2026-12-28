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
  "id": 784,
  "issue": "https://github.com/kburson/aitm/issues/784",
  "kind": "story",
  "origin": ".aitm/stories/007/784/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters F09 follow-up] Route Usage installer runtime and receipt writes through the filesystem adapter",
  "trips": []
}
---

# [External adapters F09 follow-up] Route Usage installer runtime and receipt writes through the filesystem adapter

[Issue](https://github.com/kburson/aitm/issues/784)

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/784)

Part of #642 and prerequisite for #695. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 4 active hours
**Delivery target** · One PR directly to `trunk`
**Prerequisites** · #661, #769

## Scope

Route `_write_runtime_file`, launch agent definition write/replace/remove and install operation receipt cleanup through the selected private filesystem adapter. Preserve exclusive creation, captured owner and mode, exact saved bytes, fsync/replace order, and failure compensation. Use the normal install entrypoint, fake service policy, and the minimal existing native custody witness. Keep version-pruning and venv bootstrap separate.

## Acceptance

- [ ] Retire the exact direct calls in this scope and preserve existing operation behavior and refusal.
- [ ] Exercise the native adapter with named fake successors for any moved policy assertions.
- [ ] Independently review the exact signed candidate and verify landed trunk.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T08:30:07Z` and the exact landed tree.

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

