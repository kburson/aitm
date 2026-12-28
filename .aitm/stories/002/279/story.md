---
{
  "blocked-by": [
    278
  ],
  "blocking": [
    289,
    291
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/133-native-progress-20261116-279.json",
    "plan/2026-11-13-279-manual-recovery-plan.md",
    "plan/closure-receipt.json",
    "plan/delivery.json",
    "plan/final-trunk-green.json",
    "plan/hosted-signature.json",
    "plan/premerge-rules.json",
    "plan/premerge-verifier.json",
    "plan/reviews/formal-review.md",
    "plan/reviews/plan-review.md",
    "plan/reviews/source-assessment.md",
    "plan/shadow.json",
    "plan/tree-disposition.json",
    "plan/trusted-verifier.json",
    "retro/2026-11-13-279-implementer-retrospective.md"
  ],
  "id": 279,
  "issue": "https://github.com/kburson/aitm/issues/279",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/2026-11-12-133-ci-warning-manual-recovery-replan.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133] Rehearse manual repair and verified trunk recovery",
  "trips": []
}
---

# [#133] Rehearse manual repair and verified trunk recovery

[Issue](https://github.com/kburson/aitm/issues/279)

<!-- aitm-133-advisory-manual-recovery -->

Parent #133. Rank 90. Required predecessor #278.

Consume the durable advisory incident. Use one nominated repair through existing #103 and independent review, then verify a fresh complete green run on repaired current trunk before operator resume. Exercise stale green, repeated failure, infrastructure-only recovery and rollback with an active incident. Keep merge and pause operations manual.

[Reviewed replacement scope](https://github.com/kburson/aitm/blob/7d5e0d332ef328c48c4e3428089cb33253c65a8e/.aitm/stories/001/133/plan/2026-11-12-133-ci-warning-manual-recovery-replan.md).

## Reviewed plan

[Implementation plan](plan/2026-11-13-279-manual-recovery-plan.md) · [Independent review](plan/reviews/plan-review.md).

## Tested manual recovery

[Local tests](plan/local-test.log) · [Actual repair and green push in shadow](plan/shadow.json) · [Rehearsal script](plan/actual-repair.py) · [PR #284](https://github.com/kburson/aitm/pull/284). The replacement keeps late authenticated failures, revokes stale acknowledgments and binds explicit operator acknowledgment to exact current artifact and timestamp evidence.

## Independent source assessment

[Exact-head source assessment](plan/reviews/source-assessment.md) verified the corrected implementation and reproduced the governed repair rehearsal.

## Exact candidate and review

[Trusted #103 verifier](plan/trusted-verifier.json) · [Signed review](plan/reviews/formal-review.md).

## Delivery

[Verified exact-tree delivery](plan/delivery.json) · [Pre-merge #103 verifier](plan/premerge-verifier.json).

## Closure

[Verified closure receipt](plan/closure-receipt.json).

## Implementer sign-off

[Signed retrospective](retro/2026-11-13-279-implementer-retrospective.md).

## Post-merge verification

[Canonical protected trunk green](plan/final-trunk-green.json) verified the final merge commit, exact successful attempt and push artifact.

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

