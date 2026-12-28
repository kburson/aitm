---
{
  "blocked-by": [
    657,
    781,
    782
  ],
  "blocking": [
    694
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/source-review.md",
    "retro/delivery.md",
    "retro/trusted-verifier.json"
  ],
  "id": 802,
  "issue": "https://github.com/kburson/aitm/issues/802",
  "kind": "story",
  "origin": ".aitm/stories/008/802/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters G03 budget follow-up] Reduce the Core file-transport witness Git starts",
  "trips": []
}
---

# [External adapters G03 budget follow-up] Reduce the Core file-transport witness Git starts

[Issue](https://github.com/kburson/aitm/issues/802)

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/802)

Part of #642. Blocks #694. Estimated active effort **4 hours**. Dependencies #657 #781 #782. Deliver independently to `trunk`.

Keep the stable G03 observation and isolated fetch witness nodes and preserve their native file-transport, exact-candidate, and nonmutation assertions. Share only their hermetic fixture and consolidate redundant validation and direct-ref reads where semantics can be proven. Retain Git validation for distinct and nontrivial refs and remote names, and fail closed on symbolic or malformed replies. Require calibrated Linux proof of fewer than ten setup, call, teardown and descendant Git starts for the full named G03 witness. Do not change G11 or the accepted aggregate or host qualification requirements.

Confirmed by the [exact source guard audit](https://github.com/kburson/aitm/blob/40022f2123fb1e1de6c3b3b87e23776b7d94ead9/tools/ci/external_call_policy.json). Use the [accepted adapter design](https://github.com/kburson/aitm/pull/644). Require independently reviewed exact-candidate CI and signed trunk verification.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T09:08:42Z` and the exact landed tree.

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

