---
{
  "blocked-by": [
    681,
    688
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
  "id": 800,
  "issue": "https://github.com/kburson/aitm/issues/800",
  "kind": "story",
  "origin": ".aitm/stories/008/800/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters R10 TIA follow-up] Route TIA local uv and pytest through typed process adapters",
  "trips": []
}
---

# [External adapters R10 TIA follow-up] Route TIA local uv and pytest through typed process adapters

[Issue](https://github.com/kburson/aitm/issues/800)

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/800)

Part of #642. Blocks #695. Estimated active effort **3 hours**. Dependencies #688 #681. Deliver independently to `trunk`.

Replace the local TIA raw process launch helper with selected uv and pytest operations. Preserve executable choice, locked preparation, flags, approved environment, deadlines and evidence semantics. Verify exact requests and failure mapping with fake launches and reuse minimal existing native runtime proof. Keep filesystem workspace setup independent.

Confirmed by the [exact source guard audit](https://github.com/kburson/aitm/blob/40022f2123fb1e1de6c3b3b87e23776b7d94ead9/tools/ci/external_call_policy.json). Use the [accepted adapter design](https://github.com/kburson/aitm/pull/644). Require independently reviewed exact-candidate CI and signed trunk verification.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T09:53:50Z` and the exact landed tree.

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

