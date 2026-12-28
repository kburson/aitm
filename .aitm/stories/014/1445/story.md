---
{
  "blocked-by": [],
  "blocking": [
    1402
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "design/reviews/1445-design-xpr-01/author-response-1.md",
    "design/reviews/1445-design-xpr-01/portable/author-response-1.md",
    "design/reviews/1445-design-xpr-01/portable/patch-000.diff",
    "design/reviews/1445-design-xpr-01/portable/patch-001.diff",
    "design/reviews/1445-design-xpr-01/portable/review-manifest.md",
    "design/reviews/1445-design-xpr-01/portable/reviewer-response-1.md",
    "design/reviews/1445-design-xpr-01/preflight-time.txt",
    "design/reviews/1445-design-xpr-01/preflight.md",
    "design/reviews/1445-design-xpr-01/request-1.md",
    "design/reviews/1445-design-xpr-01/reviewer-response-1.md",
    "design/reviews/1445-design-xpr-01/run-1.json",
    "design/reviews/1445-design-xpr-01/start-1.txt",
    "design/reviews/1445-design-xpr-01/validation.txt",
    "design/updates.md",
    "plan/admission.json",
    "plan/baseline.txt",
    "plan/delivery-checklist.md",
    "plan/direct-review.md",
    "plan/evidence/red.txt",
    "plan/evidence/replay.txt",
    "plan/reviews/1445-plan-xpr-01/author-response-1.md",
    "plan/reviews/1445-plan-xpr-01/portable/author-response-1.md",
    "plan/reviews/1445-plan-xpr-01/portable/patch-000.diff",
    "plan/reviews/1445-plan-xpr-01/portable/patch-001.diff",
    "plan/reviews/1445-plan-xpr-01/portable/review-manifest.md",
    "plan/reviews/1445-plan-xpr-01/portable/reviewer-response-1.md",
    "plan/reviews/1445-plan-xpr-01/request-1.md",
    "plan/reviews/1445-plan-xpr-01/reviewer-response-1.md",
    "plan/reviews/1445-plan-xpr-01/run-1.json",
    "plan/reviews/1445-plan-xpr-01/start-1.txt",
    "plan/reviews/1445-plan-xpr-01/validation.txt",
    "plan/updates.md",
    "retro/close.md",
    "retro/cost.md"
  ],
  "id": 1445,
  "issue": "https://github.com/kburson/aitm/issues/1445",
  "kind": "defect",
  "origin": ".aitm/stories/014/1445/events.jsonl#L1",
  "parent": null,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Defect] Import the ten blocked legacy story updates without losing evidence",
  "trips": []
}
---

# [Defect] Import the ten blocked legacy story updates without losing evidence

[Issue](https://github.com/kburson/aitm/issues/1445)

Blocks #1402 · P0 · Rank 100 · M · Estimate 3 agent-hours

## Failure

The installed v0 dry run at planning `1ceffa1bd` rejects ten `core.story.updated` records on #1238, #1402, #1438–#1442. This prevents cutover prediction. Six are cleanup rank and estimate updates.

## Smallest deliverable

Given the ten pinned inputs, classify only reviewed payloads and provenance. Preserve raw bytes, order and provenance. Map each once during dry run without granting a lifecycle transition or issuing an identity.

## Independent acceptance

Exercise all ten, one malformed variant and an unknown required type. Both invalid cases must still block. Repeated mapping must agree. Compare the full dry run against the baseline. Clear exactly these ten blockers, retain the three #1158 opaque records and preserve all 52 issuance reservations. On the pinned input expect 9,798 mapped events and three opaque records. Zero remote effects.

Attach a failing baseline and passing replay with exact build, pinned inputs, observed effects and measured effort. Start with isolated tests. This defect alone cannot close #1402.

## Stop conditions

Stop on ambiguous meaning or any unrelated mapping change. No historical edits, blanket allowlist, declaration override or migration apply. Stop at four agent-hours per defect including reviews. Report the failing boundary and seek owner direction before expanding scope.

## Review gates

- [x] Grok XPR accepted the exact story design.
- [x] Separate Grok XPR accepted the exact implementation plan before implementation.
- [x] Grok XPR accepted each PR at its current head before merge. Verify required CI and independent reviews. Renew review after changes.

Advisory consultations do not satisfy these gates. Owner authorized #1445 delivery using [formal direct sessions](plan/direct-review.md). See [delivery record](plan/delivery-checklist.md). No migration apply or cutover.

[Recovery milestones](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1402/plan/2026-12-25-recovery.md)

Linked PR [#1450](https://github.com/kburson/aitm/pull/1450) · [Sign-off](retro/close.md) · [Agent Cost](retro/cost.md)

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

