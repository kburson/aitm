---
{
  "blocked-by": [
    147,
    288
  ],
  "blocking": [
    293
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/133-native-progress-20261116-292.json",
    "plan/2026-11-15-292-fast-story-shadow-plan.md",
    "plan/2026-11-15-292-hosted-shadow-results.md",
    "plan/closure-receipt.json",
    "plan/delivery.json",
    "plan/fallback/closed-probe.json",
    "plan/fallback/shadow-admission-review.md",
    "plan/fallback/shadow-admission.json",
    "plan/fallback/verified.json",
    "plan/formal-review.md",
    "plan/hosted-signature.json",
    "plan/local-corrected.json",
    "plan/premerge-rules.json",
    "plan/premerge-verifier.json",
    "plan/reviews/formal-review.md",
    "plan/selected/closed-probe.json",
    "plan/selected/shadow-admission-review.md",
    "plan/selected/shadow-admission.json",
    "plan/selected/verified.json",
    "plan/shadow-admission-review.md",
    "plan/shadow-admission.json",
    "plan/shadow-evidence-review.md",
    "plan/tree-disposition.json",
    "plan/trusted-verifier.json"
  ],
  "id": 292,
  "issue": "https://github.com/kburson/aitm/issues/292",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/2026-11-14-133-behavior-driven-validation-plan.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133] Build a candidate-bound fast story validation shadow runner",
  "trips": []
}
---

# [#133] Build a candidate-bound fast story validation shadow runner

[Issue](https://github.com/kburson/aitm/issues/292)

Parent #133. Rank 120.

Build a bounded hosted fast-path shadow runner on reviewed inputs. Bind exact base, head and tested tree. Independently reconcile selected and mandatory IDs, outcomes, fallback and protected evidence custody. Record any unqualified input classes.

[Reviewed epic plan](../../001/133/plan/2026-11-14-133-behavior-driven-validation-plan.md). #103 governs production.

## Bounded hosted runner

[Implementation plan](plan/2026-11-15-292-fast-story-shadow-plan.md) specifies exact input and fallback evidence.

## Test candidate

[Draft PR #314](https://github.com/kburson/aitm/pull/314) includes the pinned independent signature and exact path/content archive checks. [Local candidate](plan/local-corrected.json) reconciled both complete collections and all seven required outcomes. [Initial #103 quality log](plan/quality-first.log) retained for the correction.

## Exact candidate and review

[Trusted #103 verifier](plan/trusted-verifier.json) · [Signed review](plan/reviews/formal-review.md).

## Delivery

[Verified exact-tree delivery](plan/delivery.json) · [Pre-merge #103 verifier](plan/premerge-verifier.json).

## Hosted selected admission

[Signed admission](plan/shadow-admission.json) · [Independent review](plan/shadow-admission-review.md). This exact record authorizes the shadow probe.

## Hosted fallback admission

[Signed admission](plan/shadow-admission.json) · [Independent review](plan/shadow-admission-review.md). This exact record authorizes the shadow probe.

## Qualified bounded hosted evidence

[Hosted selected and fallback results](plan/2026-11-15-292-hosted-shadow-results.md) · [Signed independent review](plan/shadow-evidence-review.md) · [Exact source deployment review](plan/formal-review.md).

The Markdown-only hosted probe verified the exact seven mandatory tests and native child witnesses. The executable-scope probe returned full-required without running pytest. Both tested inputs were independently signed and are qualified only within this shadow profile. #103 retains production merge authority.

## Closure

[Verified closure receipt](plan/closure-receipt.json).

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

