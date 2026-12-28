---
{
  "blocked-by": [
    693,
    757,
    778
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
  "id": 811,
  "issue": "https://github.com/kburson/aitm/issues/811",
  "kind": "story",
  "origin": ".aitm/stories/008/811/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters R11 journal follow-up] Separate paired journal restart policy from native transcript custody",
  "trips": []
}
---

# [External adapters R11 journal follow-up] Separate paired journal restart policy from native transcript custody

[Issue](https://github.com/kburson/aitm/issues/811)

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/811)

Part of #642. Blocks #695. Estimated active effort **4 hours**. Dependencies #757 #778 #693. Deliver independently to `trunk`.

Preserve the stable paired journal restart test ID and its intentional final-authority refusal, committed-prefix and next-turn resumption assertions. Drive routing and restart policy with deterministic source and storage fakes. Keep the existing native transcript append, prefix, descriptor and link refusal proofs and the real SQLite migration and reopen witnesses. Diagnose the reproduced ancestor-metadata dependence without weakening the production freshness or refusal contract.

Confirmed by the [exact source guard audit](https://github.com/kburson/aitm/blob/ae76528e33931165f743105c36c4ff387ca8893c/tools/ci/external_call_policy.json). Use the [accepted adapter design](https://github.com/kburson/aitm/pull/644). Require independently reviewed exact-candidate CI and signed trunk verification.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T10:47:34Z` and the exact landed tree.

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

