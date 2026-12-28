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
    "design/launcher.md",
    "design/reviews/1446-design-xpr-01/author-response-1.md",
    "design/reviews/1446-design-xpr-01/portable/author-response-1.md",
    "design/reviews/1446-design-xpr-01/portable/patch-000.diff",
    "design/reviews/1446-design-xpr-01/portable/patch-001.diff",
    "design/reviews/1446-design-xpr-01/portable/review-manifest.md",
    "design/reviews/1446-design-xpr-01/portable/reviewer-response-1.md",
    "design/reviews/1446-design-xpr-01/request-1.md",
    "design/reviews/1446-design-xpr-01/reviewer-response-1.md",
    "design/reviews/1446-design-xpr-01/run-1.json",
    "design/reviews/1446-design-xpr-01/start-1.txt",
    "design/reviews/1446-design-xpr-01/validation.txt",
    "plan/admission.json",
    "plan/baseline.txt",
    "plan/delivery-checklist.md",
    "plan/direct-review.md",
    "plan/evidence/control.json",
    "plan/evidence/first.json",
    "plan/evidence/repeat.json",
    "plan/launcher.md",
    "plan/readmission.json",
    "plan/replay.md",
    "plan/reviews/1446-plan-xpr-01/author-response-1.md",
    "plan/reviews/1446-plan-xpr-01/author-response-2.md",
    "plan/reviews/1446-plan-xpr-01/portable/author-response-1.md",
    "plan/reviews/1446-plan-xpr-01/portable/author-response-2.md",
    "plan/reviews/1446-plan-xpr-01/portable/patch-000.diff",
    "plan/reviews/1446-plan-xpr-01/portable/patch-001.diff",
    "plan/reviews/1446-plan-xpr-01/portable/patch-002.diff",
    "plan/reviews/1446-plan-xpr-01/portable/review-manifest.md",
    "plan/reviews/1446-plan-xpr-01/portable/reviewer-response-1.md",
    "plan/reviews/1446-plan-xpr-01/portable/reviewer-response-2.md",
    "plan/reviews/1446-plan-xpr-01/request-1.md",
    "plan/reviews/1446-plan-xpr-01/request-2.md",
    "plan/reviews/1446-plan-xpr-01/reviewer-response-1.md",
    "plan/reviews/1446-plan-xpr-01/reviewer-response-2.md",
    "plan/reviews/1446-plan-xpr-01/run-1.json",
    "plan/reviews/1446-plan-xpr-01/run-2.json",
    "plan/reviews/1446-plan-xpr-01/start-1.txt",
    "plan/reviews/1446-plan-xpr-01/start-2.txt",
    "plan/reviews/1446-plan-xpr-01/validation.txt",
    "retro/close.md",
    "retro/cost.md",
    "retro/landed.json"
  ],
  "id": 1446,
  "issue": "https://github.com/kburson/aitm/issues/1446",
  "kind": "defect",
  "origin": ".aitm/stories/014/1446/events.jsonl#L1",
  "parent": null,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Defect] Detect a mismatched installed launcher before starting native work",
  "trips": []
}
---

# [Defect] Detect a mismatched installed launcher before starting native work

[Issue](https://github.com/kburson/aitm/issues/1446)

Blocks #1402 · P0 · Rank 110 · S · Estimate 2 agent-hours

## Failure

The PATH build `0edce47af26f` and reviewed Core report the same version. Only the reviewed entry point accepts the draft issuer, plan-entry issuer and projection reader. A version check alone can select an unusable runtime.

## Smallest deliverable

For this adoption run, resolve the explicitly pinned isolated installation and verify its interpreter, package bytes, imports and required interfaces before any command with effects. Report the selected build and any mismatch. Verify the draft issuer, plan-entry issuer and projection reader parameters explicitly.

## Independent acceptance

Exercise two same-version builds. The stale build stops before any write. The approved build runs one disconnected read through the selected entry point. A changed payload fails. Preserve the selection receipt across a second invocation. Assert zero external sends.

Attach a failing baseline and passing replay with exact build, pinned inputs, observed effects and measured effort. Start with isolated tests. This defect alone cannot close #1402.

## Stop conditions

Stop before changing PATH or installing globally. Leave general release selection to #1260 and #1264. Selection alone grants no hosted authority. Stop at four agent-hours per defect including reviews. Report the failing boundary and seek owner direction before expanding scope.

## Review gates

- [x] Grok XPR accepted the exact story design.
- [x] Separate Grok XPR accepted the exact implementation plan before implementation.
- [x] Grok XPR accepted each PR at its current head before merge. Verify required CI and independent reviews. Renew review after changes.

Advisory consultations do not satisfy these gates. Owner authorized #1446 delivery using [formal direct sessions](plan/direct-review.md). See [delivery record](plan/delivery-checklist.md). No migration apply or cutover.

[Recovery milestones](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1402/plan/2026-12-25-recovery.md)

Linked PR [#1451](https://github.com/kburson/aitm/pull/1451) · [Sign-off](retro/close.md) · [Agent Cost](retro/cost.md)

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

