---
{
  "blocked-by": [
    755
  ],
  "blocking": [
    694,
    802,
    836
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/source-review.md",
    "retro/delivery.md",
    "retro/trusted-verifier.json"
  ],
  "id": 782,
  "issue": "https://github.com/kburson/aitm/issues/782",
  "kind": "story",
  "origin": ".aitm/stories/007/782/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters C04 prerequisite] Qualify Linux observer coverage for real Git helpers",
  "trips": []
}
---

# [External adapters C04 prerequisite] Qualify Linux observer coverage for real Git helpers

[Issue](https://github.com/kburson/aitm/issues/782)

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/782)

Part of #642 and prerequisite for #694. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 4 active hours
**Delivery target** · One PR directly to `trunk`
**Prerequisites** · #755

## Scope

Extend the calibrated Linux process observer to attribute Git's real executable families, including positively identified hardlinked or separately pinned helper programs, across actual Core file-transport witnesses. Preserve fail-closed treatment of unknown executable images, descendant attribution, and containment. Add an explicit trusted checkout import-root selection if the existing helper suites require it. Record normalized evidence without raw process arguments or credentials.

## Acceptance

- [ ] Show exact selected Git executable and helper identities, fixture phase and descendant counts, and a refusal on unclassified or conflicting images.
- [ ] Reproduce the Linux Core observation and leased-push proof on the existing supported runner. Preserve the unchanged native Bubblewrap probe. Record measured counts even when they exceed the #694 policy. Do not increase or reinterpret that policy.
- [ ] Use exact independent review, candidate CI and landed trunk verification.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T08:01:20Z` and the exact landed tree.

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

