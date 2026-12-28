---
{
  "blocked-by": [],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/1475-on-1476.md",
    "plan/delivery-checklist.md",
    "plan/evidence/1475-on-1476.json",
    "retro/closed.json",
    "retro/native-validation/5c8431a49398f0592b0ad08486c4d7ab4e1470de271c87c2f2a03cf736983545/request.json",
    "retro/signoff.md",
    "retro/trunk.json"
  ],
  "id": 1476,
  "issue": "https://github.com/kburson/aitm/issues/1476",
  "kind": "story",
  "origin": ".aitm/stories/014/1476/story.md",
  "parent": null,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Story] Simplify signoff to one audit commit per story or epic",
  "trips": []
}
---

# [Story] Simplify signoff to one audit commit per story or epic

[Issue](https://github.com/kburson/aitm/issues/1476)

Part of #1455. In #1475, three field updates took nearly 15 minutes and ten planning commits. Spike E recovered from an interruption with one audit commit in an offline prototype.

As the owner, I want one clear record of what changed when I sign off a story or epic.

- [x] Read the project values, apply only needed changes and verify the results. Publish one audit commit per signoff with the subject, actor, time, operation, original and final values, and outcomes. No per-field signatures or proposal, claim and confirmation commits.
- [x] Keep the original values locally until publication. Interrupt after two writes, restart and verify only missing changes run. Retrying a completed signoff adds no writes or commits. A rejected write prevents successful signoff.
- [x] Rerun #1475 on the installed build using disconnected copies. Close the child, promote and close the parent. Verify both terminal states, all 14 existing checks per subject, receipts, no pending effects and one audit commit each. Missing or stale child evidence must prevent parent closure. Report elapsed times.

Scope is signoff only. No live operations.

[Delivery and verification](plan/delivery-checklist.md) · [Agent Cost](retro/signoff.md)

<details><summary>State history</summary>

```json
[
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

