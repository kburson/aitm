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
    "design/repair.md",
    "design/reviews/1449-design-xpr-01/author-response-1.md",
    "design/reviews/1449-design-xpr-01/author-response-2.md",
    "design/reviews/1449-design-xpr-01/portable/author-response-1.md",
    "design/reviews/1449-design-xpr-01/portable/author-response-2.md",
    "design/reviews/1449-design-xpr-01/portable/patch-000.diff",
    "design/reviews/1449-design-xpr-01/portable/patch-001.diff",
    "design/reviews/1449-design-xpr-01/portable/patch-002.diff",
    "design/reviews/1449-design-xpr-01/portable/review-manifest.md",
    "design/reviews/1449-design-xpr-01/portable/reviewer-response-1.md",
    "design/reviews/1449-design-xpr-01/portable/reviewer-response-2.md",
    "design/reviews/1449-design-xpr-01/request-1.md",
    "design/reviews/1449-design-xpr-01/request-2.md",
    "design/reviews/1449-design-xpr-01/reviewer-response-1.md",
    "design/reviews/1449-design-xpr-01/reviewer-response-2.md",
    "design/reviews/1449-design-xpr-01/run-1.json",
    "design/reviews/1449-design-xpr-01/run-2.json",
    "design/reviews/1449-design-xpr-01/start-1.txt",
    "design/reviews/1449-design-xpr-01/start-2.txt",
    "design/reviews/1449-design-xpr-01/validation.txt",
    "plan/admission.json",
    "plan/baseline.txt",
    "plan/delivery-checklist.md",
    "plan/direct-review.md",
    "plan/evidence/packages.txt",
    "plan/evidence/results.json",
    "plan/evidence/wheels.txt",
    "plan/readmission.json",
    "plan/repair.md",
    "plan/replay.md",
    "plan/reviews/1449-plan-xpr-01/author-response-1.md",
    "plan/reviews/1449-plan-xpr-01/portable/author-response-1.md",
    "plan/reviews/1449-plan-xpr-01/portable/patch-000.diff",
    "plan/reviews/1449-plan-xpr-01/portable/patch-001.diff",
    "plan/reviews/1449-plan-xpr-01/portable/review-manifest.md",
    "plan/reviews/1449-plan-xpr-01/portable/reviewer-response-1.md",
    "plan/reviews/1449-plan-xpr-01/request-1.md",
    "plan/reviews/1449-plan-xpr-01/reviewer-response-1.md",
    "plan/reviews/1449-plan-xpr-01/run-1.json",
    "plan/reviews/1449-plan-xpr-01/start-1.txt",
    "plan/reviews/1449-plan-xpr-01/validation.txt",
    "plan/reviews/1449-plan-xpr-02/author-response-1.md",
    "plan/reviews/1449-plan-xpr-02/author-response-2.md",
    "plan/reviews/1449-plan-xpr-02/portable/author-response-1.md",
    "plan/reviews/1449-plan-xpr-02/portable/author-response-2.md",
    "plan/reviews/1449-plan-xpr-02/portable/patch-000.diff",
    "plan/reviews/1449-plan-xpr-02/portable/patch-001.diff",
    "plan/reviews/1449-plan-xpr-02/portable/patch-002.diff",
    "plan/reviews/1449-plan-xpr-02/portable/review-manifest.md",
    "plan/reviews/1449-plan-xpr-02/portable/reviewer-response-1.md",
    "plan/reviews/1449-plan-xpr-02/portable/reviewer-response-2.md",
    "plan/reviews/1449-plan-xpr-02/request-1.md",
    "plan/reviews/1449-plan-xpr-02/request-2.md",
    "plan/reviews/1449-plan-xpr-02/reviewer-response-1.md",
    "plan/reviews/1449-plan-xpr-02/reviewer-response-2.md",
    "plan/reviews/1449-plan-xpr-02/run-1.json",
    "plan/reviews/1449-plan-xpr-02/run-2.json",
    "plan/reviews/1449-plan-xpr-02/start-1.txt",
    "plan/reviews/1449-plan-xpr-02/start-2.txt",
    "plan/reviews/1449-plan-xpr-02/validation.txt",
    "retro/close.md",
    "retro/cost.md"
  ],
  "id": 1449,
  "issue": "https://github.com/kburson/aitm/issues/1449",
  "kind": "defect",
  "origin": ".aitm/stories/014/1449/events.jsonl#L1",
  "parent": null,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Defect] Recover one interrupted Project field repair without a duplicate write",
  "trips": []
}
---

# [Defect] Recover one interrupted Project field repair without a duplicate write

[Issue](https://github.com/kburson/aitm/issues/1449)

Blocks #1402 · P0 · Rank 140 · M · Estimate 4 agent-hours

## Failure

The #1437 fixture began with matching fields. The live observer holds when repair is required. An interrupted repair has no demonstrated end-to-end recovery through that path.

## Smallest deliverable

For one synthetic Status mismatch under the bounded pilot single-writer rule, derive the intended value from published native evidence. Check the prior value, exact grant and other writers before a single claimed effect. Verify independently afterward and again after publication. Use #1437’s published child fixture with a deliberate prior Status mismatch and the same claim and observation conventions as issuance. Reuse the separate reader for verification. Receipt issuance remains outside this repair.

## Independent acceptance

In isolation, prove zero sends for an already correct value. Inject a lost response after one change, restart and reconcile without resending. Hold on drift, ambiguous readback or missing authority. Retain evidence for before, intended, observed and final state.

Attach a failing baseline and passing replay with exact build, pinned inputs, observed effects and measured effort. Start with isolated tests. This defect alone cannot close #1402.

## Stop conditions

Stop after one field. No generic setter, force overwrite, fabricated atomicity, other fields, closure or live operation. Preserve default refusal outside the approved case. Stop at four agent-hours per defect including reviews. Report the failing boundary and seek owner direction before expanding scope.

## Review gates

- [x] Grok XPR accepted the exact story design.
- [x] Separate Grok XPR accepted the exact implementation plan before implementation.
- [x] Grok XPR accepted each PR at its current head before merge. Verify required CI and independent reviews. Renew review after changes.

Advisory consultations do not satisfy these gates. Owner authorized #1449 delivery using [formal direct sessions](plan/direct-review.md). See [delivery record](plan/delivery-checklist.md). No migration apply or cutover.

[Recovery milestones](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1402/plan/2026-12-25-recovery.md)

## Delivery

Linked PR [#1454](https://github.com/kburson/aitm/pull/1454) merged as de361838e. [Signed delivery record](retro/close.md) · [Installed replay](plan/replay.md)

## Agent Cost

| Agent or sample | Duration ms | Cached input tokens | New input tokens | Output tokens | Provider USD | Billed USD |
|---|---:|---:|---:|---:|---:|---:|
| Codex author, SAR and closure | Unknown | Unknown | Unknown | Unknown | Unknown | Unknown |
| Grok 4.7 High design 01 XPR round 1 | 221214 | 8832 | 17369 | 18908 | 0.05188468 | Unknown |
| Grok 4.7 High design 01 XPR round 2 | 109299 | 8832 | 43618 | 9873 | 0.0513026 | Unknown |
| Grok 4.7 High plan 01 XPR round 1 | 231960 | 8832 | 18303 | 21923 | 0.0586704 | Unknown |
| Grok 4.7 High plan 02 XPR round 1 | 347154 | 8832 | 18622 | 31163 | 0.07773692 | Unknown |
| Grok 4.7 High plan 02 XPR round 2 | 61580 | 8832 | 58374 | 5534 | 0.05248512 | Unknown |
| Grok 4.7 High source 01 XPR round 1 | 336011 | 8832 | 27291 | 31859 | 0.08505168 | Unknown |
| Known subtotal | 1307218 | 52992 | 183577 | 119260 | 0.37713140 | Unknown |

Partial coverage. Provider-reported Grok usage separates input and cache reads. Reasoning is included in output. Durations are CLI reports and may overlap. No independent billing or complete Codex attribution.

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

