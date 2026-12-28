---
{
  "blocked-by": [
    674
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
  "id": 796,
  "issue": "https://github.com/kburson/aitm/issues/796",
  "kind": "story",
  "origin": ".aitm/stories/007/796/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters H08 bootstrap follow-up] Share the pinned GitHub CLI release bootstrap",
  "trips": []
}
---

# [External adapters H08 bootstrap follow-up] Share the pinned GitHub CLI release bootstrap

[Issue](https://github.com/kburson/aitm/issues/796)

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/796)

Part of #642. Blocks #695. Estimated active effort **4 hours**. Dependencies #674. Deliver independently to `trunk`.

Route scheduled and category sweep pinning through one release bootstrap adapter. Select the existing reviewed Linux x86-64 and Darwin arm64 asset and exact SHA-256, verify before unpacking, and return a privately installed absolute executable. Exercise checksum, archive entry and truncation failures with synthetic input and reuse the actual offline CLI witness. Preserve CI signing bootstrap, Git checkout checks and APFS capability handling.

Confirmed by the [exact source guard audit](https://github.com/kburson/aitm/blob/40022f2123fb1e1de6c3b3b87e23776b7d94ead9/tools/ci/external_call_policy.json). Use the [accepted adapter design](https://github.com/kburson/aitm/pull/644). Require independently reviewed exact-candidate CI and signed trunk verification.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T10:03:31Z` and the exact landed tree.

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

