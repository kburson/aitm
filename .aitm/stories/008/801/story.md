---
{
  "blocked-by": [
    654,
    665
  ],
  "blocking": [
    695,
    827
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/source-review.md",
    "retro/delivery.md",
    "retro/trusted-verifier.json"
  ],
  "id": 801,
  "issue": "https://github.com/kburson/aitm/issues/801",
  "kind": "story",
  "origin": ".aitm/stories/008/801/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters G07 ownership follow-up] Bind the bounded TIA Git runner to its adapter owner",
  "trips": []
}
---

# [External adapters G07 ownership follow-up] Bind the bounded TIA Git runner to its adapter owner

[Issue](https://github.com/kburson/aitm/issues/801)

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/801)

Part of #642. Blocks #695. Estimated active effort **1 hours**. Dependencies #654 #665. Deliver independently to `trunk`.

Place the TIA bounded Git subprocess and its output pipe reads under the existing selected GitReader adapter. Preserve one deadline, byte budget, stdin, stdout, stderr and fail-closed behavior. Retain the seeded native endpoint witness and existing fake failure cases. Add no new Git path or runtime behavior.

Confirmed by the [exact source guard audit](https://github.com/kburson/aitm/blob/40022f2123fb1e1de6c3b3b87e23776b7d94ead9/tools/ci/external_call_policy.json). Use the [accepted adapter design](https://github.com/kburson/aitm/pull/644). Require independently reviewed exact-candidate CI and signed trunk verification.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T09:37:09Z` and the exact landed tree.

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

