---
{
  "blocked-by": [
    323
  ],
  "blocking": [
    338,
    339
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/133-native-progress-20261116-337.json",
    "plan/2026-11-15-337-full-pr-and-rollback-plan.md",
    "plan/2026-11-15-337-full-pr-and-rollback-results.md",
    "plan/closure-receipt.json",
    "plan/delivery.json",
    "plan/full-pr-rollback-review.md",
    "plan/production-readout.md",
    "plan/qualification-summary.json",
    "plan/reproduction.md",
    "plan/restore-review.md",
    "plan/start.json"
  ],
  "id": 337,
  "issue": "https://github.com/kburson/aitm/issues/337",
  "kind": "story",
  "origin": ".aitm/stories/003/323/plan/2026-11-15-323-missed-slot-recovery-results.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133] Measure full PR validation and rehearse rollback to #103",
  "trips": []
}
---

# [#133] Measure full PR validation and rehearse rollback to #103

[Issue](https://github.com/kburson/aitm/issues/337)

Parent #133. Required predecessor #323, delivered. Rank 160, 4 implementation agent-hours, M, P2.

Measure the complete PR path on a declared cohort of real production pull requests, tracing PR open, provider runs and retries, queue, required checks, coverage, wheel smoke, signed evidence, trusted verification, independent review and merge wherever directly observable. Retain identity, timings, exclusions and evidence gaps.

Rehearse a forward rollback to the exact ordinary full verifier and required evidence on a disposable protected GitHub repository. Copy the existing production trunk rules and add the proposed app-bound exact-check enforcement without a bypass on the normal gate. Exercise a separate trunk hold and a selected-only candidate, stop selection, restore a reviewed full-only state, prove missing, failed and superseded evidence does not authorize a merge, verify a current full green, then acknowledge and release the hold. Retain native GitHub decisions, exact test and verification receipts, and independent review.

Production is read-only apart from issue, board and planning records. #103 remains unchanged. This story conveys no cutover approval.

[Delivered #323 recovery](https://github.com/kburson/aitm/blob/214794c5ab0faf016608615f95b21d67765f260a/.aitm/stories/003/323/plan/2026-11-15-323-missed-slot-recovery-results.md).

## Pickup

[Verified native Dev state, rank and dependencies](plan/start.json).

## Measurement and rehearsal

[Bounded plan](plan/2026-11-15-337-full-pr-and-rollback-plan.md).

## Production baseline

Eight consecutive delivered PRs from the measurement window. [Timings](plan/production-readout.md) · [Native evidence and replay](plan/production-evidence.zip). The [rehearsal plan](plan/2026-11-15-337-full-pr-and-rollback-plan.md) binds all six canonical job contexts.

## Hosted rollback evidence

[Results](plan/2026-11-15-337-full-pr-and-rollback-results.md) · [Retained native evidence](plan/rollback-evidence.zip) · [Exact archive hashes](plan/SHA256SUMS).

## Independent acceptance

[Signed review](plan/full-pr-rollback-review.md) accepts the production cohort measurement and the disposable rollback. Production CI missed the measured timing target and #103 remains authoritative.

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

