---
{
  "blocked-by": [
    668,
    673
  ],
  "blocking": [
    677
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/source-review.md",
    "retro/delivery.md",
    "retro/trusted-verifier.json"
  ],
  "id": 742,
  "issue": "https://github.com/kburson/aitm/issues/742",
  "kind": "story",
  "origin": ".aitm/stories/007/742/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters H11 prerequisite] Land the pinned CI artifact custody entry point",
  "trips": []
}
---

# [External adapters H11 prerequisite] Land the pinned CI artifact custody entry point

[Issue](https://github.com/kburson/aitm/issues/742)

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/742)

Part of #642. Implements the accepted design’s requirement to land trusted adapter dependencies before switching workflow callers. Blocks #677.

**Interface** · GitHub Actions artifact custody
**Estimate** · 3 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · #668 and #673

## Scope

Land an independently pinnable entry point for typed Actions artifact metadata and archive, run-attempt and job requests. It must be usable by a checkout-free signing job. Keep workflow adoption and existing signing policy in #677 so that workflow can pin a reviewed revision already on trunk.

## Acceptance

- [ ] Exercise artifact/run substitution, receipt mismatch and missing pin with credentialless evidence fixtures.
- [ ] Preserve the exact artifact, attempt, runner and job bindings expected by current consumers.
- [ ] Pass independent review, exact signed candidate checks and exact landed trunk validation.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T05:44:37Z` and the exact landed tree.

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

