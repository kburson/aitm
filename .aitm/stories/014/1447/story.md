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
    "design/draft.md",
    "design/reviews/1447-design-xpr-01/author-response-1.md",
    "design/reviews/1447-design-xpr-01/author-response-2.md",
    "design/reviews/1447-design-xpr-01/portable/author-response-1.md",
    "design/reviews/1447-design-xpr-01/portable/author-response-2.md",
    "design/reviews/1447-design-xpr-01/portable/patch-000.diff",
    "design/reviews/1447-design-xpr-01/portable/patch-001.diff",
    "design/reviews/1447-design-xpr-01/portable/patch-002.diff",
    "design/reviews/1447-design-xpr-01/portable/review-manifest.md",
    "design/reviews/1447-design-xpr-01/portable/reviewer-response-1.md",
    "design/reviews/1447-design-xpr-01/portable/reviewer-response-2.md",
    "design/reviews/1447-design-xpr-01/request-1.md",
    "design/reviews/1447-design-xpr-01/request-2.md",
    "design/reviews/1447-design-xpr-01/reviewer-response-1.md",
    "design/reviews/1447-design-xpr-01/reviewer-response-2.md",
    "design/reviews/1447-design-xpr-01/run-1.json",
    "design/reviews/1447-design-xpr-01/run-2.json",
    "design/reviews/1447-design-xpr-01/start-1.txt",
    "design/reviews/1447-design-xpr-01/start-2.txt",
    "design/reviews/1447-design-xpr-01/validation.txt",
    "plan/admission.json",
    "plan/baseline.txt",
    "plan/delivery-checklist.md",
    "plan/direct-review.md",
    "plan/draft.md",
    "plan/evidence/claim.json",
    "plan/evidence/duplicate.json",
    "plan/evidence/expired.json",
    "plan/evidence/foreign.json",
    "plan/evidence/hidden.json",
    "plan/evidence/packages.txt",
    "plan/evidence/recover.json",
    "plan/evidence/send.json",
    "plan/evidence/unrelated.json",
    "plan/evidence/visibility.json",
    "plan/evidence/wheels.txt",
    "plan/readmission.json",
    "plan/replay.md",
    "plan/reviews/1447-plan-xpr-01/author-response-1.md",
    "plan/reviews/1447-plan-xpr-01/author-response-2.md",
    "plan/reviews/1447-plan-xpr-01/portable/author-response-1.md",
    "plan/reviews/1447-plan-xpr-01/portable/author-response-2.md",
    "plan/reviews/1447-plan-xpr-01/portable/patch-000.diff",
    "plan/reviews/1447-plan-xpr-01/portable/patch-001.diff",
    "plan/reviews/1447-plan-xpr-01/portable/patch-002.diff",
    "plan/reviews/1447-plan-xpr-01/portable/review-manifest.md",
    "plan/reviews/1447-plan-xpr-01/portable/reviewer-response-1.md",
    "plan/reviews/1447-plan-xpr-01/portable/reviewer-response-2.md",
    "plan/reviews/1447-plan-xpr-01/request-1.md",
    "plan/reviews/1447-plan-xpr-01/request-2.md",
    "plan/reviews/1447-plan-xpr-01/reviewer-response-1.md",
    "plan/reviews/1447-plan-xpr-01/reviewer-response-2.md",
    "plan/reviews/1447-plan-xpr-01/run-1.json",
    "plan/reviews/1447-plan-xpr-01/run-2.json",
    "plan/reviews/1447-plan-xpr-01/start-1.txt",
    "plan/reviews/1447-plan-xpr-01/start-2.txt",
    "plan/reviews/1447-plan-xpr-01/validation.txt",
    "retro/close.md",
    "retro/cost.md"
  ],
  "id": 1447,
  "issue": "https://github.com/kburson/aitm/issues/1447",
  "kind": "defect",
  "origin": ".aitm/stories/014/1447/events.jsonl#L1",
  "parent": null,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Defect] Issue one public pilot parent through the installed draft issuer",
  "trips": []
}
---

# [Defect] Issue one public pilot parent through the installed draft issuer

[Issue](https://github.com/kburson/aitm/issues/1447)

Blocks #1402 · P0 · Rank 120 · M · Estimate 4 agent-hours

## Failure

The adapted #1249 operator binds the private disposable Host. Its repository and Project checks reject the approved public pilot shape before issue creation.

## Smallest deliverable

Bind the existing draft issuance interface to one approved synthetic parent intent, exact public disposable pair, actor, policy, prior state and expiry. Preserve the private fixture default. Consume one durable claim before any send. The owner’s public pilot direction supersedes the earlier private target preference. Use the existing observation and claim contracts.

## Independent acceptance

In an isolated transport test through installed Core, lose the response after one create and restart. Recover the exact issue by observation with zero resends. Reject a foreign target, visibility drift, expired grant, or duplicate match. Show the claim and redacted receipt.

Attach a failing baseline and passing replay with exact build, pinned inputs, observed effects and measured effort. Start with isolated tests. This defect alone cannot close #1402.

## Stop conditions

Stop at one draft identity. No child issuance, production access, global visibility switch, new coordinator framework or live writes. Hosted corroboration belongs to the separately authorized integration window. Stop at four agent-hours per defect including reviews. Report the failing boundary and seek owner direction before expanding scope.

## Review gates

- [x] Grok XPR accepted the exact story design.
- [x] Separate Grok XPR accepted the exact implementation plan before implementation.
- [x] Grok XPR accepted each PR at its current head before merge. Verify required CI and independent reviews. Renew review after changes.

Advisory consultations do not satisfy these gates. Owner authorized #1447 delivery using [formal direct sessions](plan/direct-review.md). See [delivery record](plan/delivery-checklist.md). No migration apply or cutover.

[Recovery milestones](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1402/plan/2026-12-25-recovery.md)

## Delivery

Linked PR [#1452](https://github.com/kburson/aitm/pull/1452) merged as 721d09fd5. [Signed delivery record](retro/close.md) · [Installed replay](plan/replay.md)

## Agent Cost

| Agent or sample | Duration ms | Cached input tokens | New input tokens | Output tokens | Provider USD | Billed USD |
|---|---:|---:|---:|---:|---:|---:|
| Codex author, SAR and closure | Unknown | Unknown | Unknown | Unknown | Unknown | Unknown |
| Grok 4.7 High design XPR round 1 | 400970 | 8832 | 17094 | 31608 | 0.07760568 | Unknown |
| Grok 4.7 High design XPR round 2 | 52041 | 25856 | 38568 | 4699 | 0.04020772 | Unknown |
| Grok 4.7 High plan XPR round 1 | 323215 | 8832 | 17725 | 25929 | 0.0664496 | Unknown |
| Grok 4.7 High plan XPR round 2 | 173002 | 8832 | 51358 | 14821 | 0.06665972 | Unknown |
| Grok 4.7 High source XPR round 1 | 310596 | 8832 | 26778 | 27586 | 0.07598592 | Unknown |
| Known subtotal | 1259824 | 61184 | 151523 | 104643 | 0.32690864 | Unknown |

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

