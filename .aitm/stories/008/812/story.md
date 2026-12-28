---
{
  "blocked-by": [
    689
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
  "id": 812,
  "issue": "https://github.com/kburson/aitm/issues/812",
  "kind": "story",
  "origin": ".aitm/stories/008/812/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters R11 process ownership follow-up] Register native Usage process identity under its adapter",
  "trips": []
}
---

# [External adapters R11 process ownership follow-up] Register native Usage process identity under its adapter

[Issue](https://github.com/kburson/aitm/issues/812)

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/812)

Part of #642. Blocks #695. Estimated active effort **1 hours**. Dependencies #689. Deliver independently to `trunk`.

Place the seven residual procfs reads and exact process image helpers under existing NativeProcessObserver ownership after confirming sole production call paths. Preserve descriptor and configured procfs validation and selected runtime behavior. Reuse the credentialless native process custody witness and fake process identity changes. Add no provider launch or duplicate native replay.

Confirmed by the [exact source guard audit](https://github.com/kburson/aitm/blob/ae76528e33931165f743105c36c4ff387ca8893c/tools/ci/external_call_policy.json). Use the [accepted adapter design](https://github.com/kburson/aitm/pull/644). Require independently reviewed exact-candidate CI and signed trunk verification.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T10:59:16Z` and the exact landed tree.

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

