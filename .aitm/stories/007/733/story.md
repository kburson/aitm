---
{
  "blocked-by": [
    656,
    667
  ],
  "blocking": [
    673
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/source-review.md",
    "retro/delivery.md",
    "retro/trusted-verifier.json"
  ],
  "id": 733,
  "issue": "https://github.com/kburson/aitm/issues/733",
  "kind": "story",
  "origin": ".aitm/stories/007/733/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters H07 prerequisite] Land the pinned CI bootstrap entry point",
  "trips": []
}
---

# [External adapters H07 prerequisite] Land the pinned CI bootstrap entry point

[Issue](https://github.com/kburson/aitm/issues/733)

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/733)

Part of #642. Implements the accepted design’s requirement to land trusted adapter dependencies before switching workflow callers. This is a prerequisite for #673.

**Interface** · Git and GitHub CI bootstrap
**Estimate** · 3 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · #656 and #667

## Scope

Provide an isolated entry point that resolves exact base and tested merge inputs through the existing trusted Git adapter and retrieves the historical observer and policy through the GitHub adapter. Bind Git objects, parent order and bootstrap digests. Keep workflow call sites in #673 so they can point to an independently reviewed revision already on trunk.

## Acceptance

- [ ] Cover missing, stale and substituted inputs with fakes and exercise exact Git object reads through the existing native contract.
- [ ] Preserve selection and observer receipt formats. Prepare the isolated entry point for the pinned workflow used by #673.
- [ ] Pass independent source review, signed exact-candidate CI and exact landed trunk validation.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T04:52:03Z` and the exact landed tree.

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

