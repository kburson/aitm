---
{
  "blocked-by": [
    650
  ],
  "blocking": [
    695,
    870
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/source-review.md",
    "retro/delivery.md"
  ],
  "id": 861,
  "issue": "https://github.com/kburson/aitm/issues/861",
  "kind": "story",
  "origin": ".aitm/stories/008/861/story.md",
  "parent": 695,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters G02 bootstrap follow-up] Select the Git ref adapter for Core bootstrap",
  "trips": []
}
---

# [External adapters G02 bootstrap follow-up] Select the Git ref adapter for Core bootstrap

[Issue](https://github.com/kburson/aitm/issues/861)

Sub-issue of #695 within #642. The G02 adapter prerequisite #650 is Done.

Use the existing Git ref transaction adapter for expected-absent creation in
Core bootstrap. Preserve the worktree exclusion gate, literal ref selection,
recovery proposal and retry behavior. Reuse the native G02 ref witness and
the fake-backed bootstrap workflow. Retire the one matching legacy fingerprint.

[Delivery PR #862](https://github.com/kburson/aitm/pull/862).

[Exact source acceptance](plan/source-review.md).

[Delivery sign-off and Actual](retro/delivery.md).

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

