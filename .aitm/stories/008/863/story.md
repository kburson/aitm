---
{
  "blocked-by": [
    833
  ],
  "blocking": [
    694
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/source-review.md",
    "retro/delivery.md"
  ],
  "id": 863,
  "issue": "https://github.com/kburson/aitm/issues/863",
  "kind": "story",
  "origin": ".aitm/stories/008/863/story.md",
  "parent": 694,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters G02 budget follow-up] Seed the linked checkout index without a Git launch",
  "trips": []
}
---

# [External adapters G02 budget follow-up] Seed the linked checkout index without a Git launch

[Issue](https://github.com/kburson/aitm/issues/863)

Use exact stage-zero index bytes and the tracked file as setup for the
existing G02 linked checkout witness. Keep actual selected Git worktree
discovery, successful and stale transactions, dirty file and index
preservation. Use an independent Git index readback outside the measured
witness. Demonstrate five complete starts on calibrated Linux. The
previous exact landed source passed the witness at six and failed the
five-start probe. Keep the combined and macOS requirements in force.

[Delivery PR #864](https://github.com/kburson/aitm/pull/864).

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

