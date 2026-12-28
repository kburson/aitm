---
{
  "blocked-by": [
    1229
  ],
  "blocking": [],
  "children": [
    1231,
    1232
  ],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/delivery-checklist.md",
    "plan/reviews/claude-390840eb9cea.json",
    "plan/reviews/claude-390840eb9cea.md",
    "plan/reviews/claude-d88f90956c04.json",
    "plan/reviews/claude-d88f90956c04.md",
    "retro/delivery.md",
    "retro/worker.md"
  ],
  "id": 1230,
  "issue": "https://github.com/kburson/aitm/issues/1230",
  "kind": "story",
  "origin": ".aitm/stories/002/264/story.md",
  "parent": 264,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#264 D3–D4] Deliver and qualify the private static dependency bundle",
  "trips": []
}
---

# [#264 D3–D4] Deliver and qualify the private static dependency bundle

[Issue](https://github.com/kburson/aitm/issues/1230)

Parent #264 · Shared batch · P3 · 6.25 estimated implementation agent-hours inclusive of both children. Depends on #1229.

## Acceptance

Deliver the renderer and its static qualification in one workstream. Preserve D3 then D4 order. Record effort once at this scope and leave unsupported child allocations unknown. No hosted or attachment publication.

Use the [accepted #264 design](https://github.com/kburson/aitm/blob/planning/.aitm/stories/002/264/design/dependency-maps.md) and [implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/002/264/plan/dependency-maps-implementation-plan.md) section D3–D4. Record pickup review, tests, exact candidate CI, independent review and trunk delivery. Use the private receipt inbox under #1210. Preserve gaps in timing and cost. No hosting, release or production migration.

## Delivery and signoff · 2026-12-17

[Linked PR #1236](https://github.com/kburson/aitm/pull/1236) delivered 390840eb9ceabd5b498d3925042c4e783743b919 to trunk 34bfe4994817853fdcf930a6446b506b505dee48. [Checklist, exact checks and replay](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1230/plan/delivery-checklist.md). The single implementation agent delivered #1231 at e152e137a and consumed it for #1232 at 365fd5c5c in the same worktree. Both components shared one candidate and receipt.

D3 emits a private Mermaid map, Graphviz SVG and audit with exclusive publication. D4 verified both historical #133 pins with 41 children, 64 internal declarations, 55 displayed internal arrows, nine witnesses and the separate gate. #142 changed from Plan to Develop. Explicit local replay passed 168 dashboard tests and 121 subtests. The #1199 pilot reproduced 14 nodes and 16 arrows across Markdown, SVG and audit. Output remains private. No attachment is authorized.

The external-call guard and Markdown check exposed missing adapter registration and list inconsistency. The Usage inventory race passed on retry without source changes. The first independent Claude CLI review required hosted Graphviz evidence. After provisioning the renderer in the existing tooling job, all eight CLI tests executed there. Final independent review PASS. Keep explicit local replay separate from hosted tests and check the executed test names.

The coordinator and implementer sign off after eight successful post-merge checks and one skipped reconciliation. The private inbox and readback agreed across 25 comparisons. 149 invocations over 159 spans. Effort = 550081 + 329020 + 375791 = 1254892 agent-ms. Engaged wall = 1105407 ms. Overlap = 149485 agent-ms. Four CI intervals union to 1623000 ms. Two separate review windows total 377539 ms. Unclassified assignment time includes pending signoff and time between reviews. The batch owns all shared effort. Both child allocations remain unknown with unallocated_shared.

## Agent Cost

Observed generation intervals summed per actor. Cache writes are supplemental. Add cached input, new input and output once. No invoice or complete price record was available. Independent observation and post-receipt administration are outside the delivery roster.

### run1230a

Pickup 1797527313126 and acknowledgement 1797530415139 in Unix milliseconds. Actual = (acknowledgement − pickup − user-only delay 0) / 3,600,000 = 0.861670 h. CI 1623000 ms and review 377539 ms are included. Report digest `6b356a513c18b3410a50024e73660db09b43703b1c89aef70f0bc820b0a8155d`.

engaged_wall 1105407 · overlap 149485 · idle 0 · unclassified 5610765

| Actor | Calls | Observed ms | Cached input | New input | Cache writes | Output | Billed USD |
|---|---:|---:|---:|---:|---:|---:|---|
| coordinator | 112 | 550081 | 14839780 | 63310 | 0 | 15747 | unknown |
| implementer | 35 | 329020 | 1574696 | 45170 | 0 | 13075 | unknown |
| reviewer | 2 | 375791 | 1316 | 223223 | 223219 | 50779 | unknown |

Claude CLI reported USD 0.7178118 for review-390840eb9cea . Billing remains unverified.

Claude CLI reported USD 0.6829938 for review-d88f90956c04 . Billing remains unverified.

## Project 24 delivery review

**Actual 0.8617 h** · Private receipt · delivery review only.

Calculation `round((1797530415139 − 1797527313126) / 3600000, 4) = 0.8617 h`. Private receipt acknowledgement minus pickup in Unix milliseconds. No parked or owner-only deduction. See the [signed reconciliation](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1210/plan/live.md). Manual delivery-review entry only. Count this batch once. Never add its component windows.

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

