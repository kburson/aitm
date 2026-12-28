---
{
  "blocked-by": [
    277
  ],
  "blocking": [
    279
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/133-native-progress-20261116-278.json",
    "plan/2026-11-13-278-durable-warning-plan.md",
    "plan/closure-receipt.json",
    "plan/delivery.json",
    "plan/hosted-signature.json",
    "plan/operator-warning.md",
    "plan/premerge-rules.json",
    "plan/premerge-verifier.json",
    "plan/reviews/formal-review.md",
    "plan/reviews/plan-review.md",
    "plan/reviews/source-assessment.md",
    "plan/shadow.json",
    "plan/tree-disposition.json",
    "plan/trusted-verifier.json",
    "retro/2026-11-13-278-implementer-retrospective.md"
  ],
  "id": 278,
  "issue": "https://github.com/kburson/aitm/issues/278",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/2026-11-12-133-ci-warning-manual-recovery-replan.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133] Publish a durable CI warning and nominate one repair",
  "trips": []
}
---

# [#133] Publish a durable CI warning and nominate one repair

[Issue](https://github.com/kburson/aitm/issues/278)

<!-- aitm-133-advisory-durable-warning -->

Parent #133. Rank 80. Required predecessor #277.

Consume authenticated advisory intake. Serialize a versioned incident, deduplicate exact-attempt notifications, retain known failures and invalidate stale repair and recovery. In shadow, verify an operator-visible warning, lost-response retry and restart. Ask the operator to pause ordinary trunk work and nominate one repair owner. The warning grants no merge or pause authority.

[Reviewed replacement scope](https://github.com/kburson/aitm/blob/7d5e0d332ef328c48c4e3428089cb33253c65a8e/.aitm/stories/001/133/plan/2026-11-12-133-ci-warning-manual-recovery-replan.md).

## Reviewed plan

[Implementation plan](plan/2026-11-13-278-durable-warning-plan.md) · [Independent review](plan/reviews/plan-review.md).

## Shadow warning and local validation

[Operator warning](plan/operator-warning.md) · [Shadow evidence](plan/shadow.json) · [Rehearsal](plan/rehearse.py) · [Local tests](plan/local-test.log) · [PR #283](https://github.com/kburson/aitm/pull/283).

## Replacement candidate

The replacement persists delayed failures, revokes stale nominations on a verified current target without a run, and binds delivery to a private operator directory. The [shadow rehearsal](plan/shadow.json) and 122 local tests passed.

## Exact observation retention

The final candidate keeps original authenticated job IDs in deduplicated receipts and refreshes a warning when a previously inherited lane becomes a current failure. All 124 local tests passed and the shadow rehearsal remained reproducible.

## Independent source assessment

[Exact-head source assessment](plan/reviews/source-assessment.md) verified the corrected implementation and reproduced the shadow evidence.

## Exact candidate and review

[Trusted #103 verifier](plan/trusted-verifier.json) · [Signed review](plan/reviews/formal-review.md).

## Delivery

[Verified exact-tree delivery](plan/delivery.json) · [Pre-merge #103 verifier](plan/premerge-verifier.json).

## Closure

[Verified closure receipt](plan/closure-receipt.json).

## Implementer sign-off

[Signed retrospective](retro/2026-11-13-278-implementer-retrospective.md).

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

