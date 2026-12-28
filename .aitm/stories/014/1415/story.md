---
{
  "blocked-by": [
    1414
  ],
  "blocking": [
    1176
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/2026-12-23-1415-retire.md",
    "plan/checks-1418.json",
    "plan/delivery-checklist.md",
    "plan/installed-1418.md",
    "plan/reviews/retire.md",
    "plan/reviews/source-1418.md",
    "plan/verified-1418.json",
    "retro/close.md"
  ],
  "id": 1415,
  "issue": "https://github.com/kburson/aitm/issues/1415",
  "kind": "story",
  "origin": ".aitm/stories/014/1415/events.jsonl#L1",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "Retire only an owned managed PR and branch through the installed provider",
  "trips": []
}
---

# Retire only an owned managed PR and branch through the installed provider

[Issue](https://github.com/kburson/aitm/issues/1415)

Parent #1 · P1 · Rank 348.3 · Prerequisite for #1176 · 4 agent-hours · M

- [x] Require authenticated ownership, exact PR, unchanged branch incarnation and retirement authorization. Refuse stale or foreign work.
- [x] Exercise partial close, moved ref, absence proof, lost reply and restart. Preserve unrelated refs and pending work on ambiguity.
- [x] Hand the installed candidate and receipts to #1176. Keep production disabled.

Delivery status · Done · [PR #1418](https://github.com/kburson/aitm/pull/1418) merged. [Signed verification, #1176 handoff and Agent Cost](https://github.com/kburson/aitm/blob/8a20cff657926b9862333b68de67a6204be23557/.aitm/stories/014/1415/retro/close.md). Live qualification remains with #1176.

<details><summary>State history</summary>

```json
[
  {
    "capability": null,
    "label": "Backlog",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "backlog",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Refine",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "refine",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Ready for Plan",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "ready-for-plan",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Plan",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "plan",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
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

