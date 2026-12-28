---
{
  "blocked-by": [
    294
  ],
  "blocking": [
    337
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/133-native-progress-20261116-323.json",
    "plan/2026-11-15-323-missed-slot-recovery-plan.md",
    "plan/2026-11-15-323-missed-slot-recovery-results.md",
    "plan/closure-receipt.json",
    "plan/delivery.json",
    "plan/in-review-board.json",
    "plan/missed-slot-recovery-review.md",
    "plan/qualification-summary.json",
    "plan/recipe/source/operator-recovery.yml",
    "plan/reproduction.md",
    "plan/start.json",
    "plan/test-board.json"
  ],
  "id": 323,
  "issue": "https://github.com/kburson/aitm/issues/323",
  "kind": "story",
  "origin": ".aitm/stories/002/294/plan/2026-11-15-294-cutover-and-rollback-plan.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133] Qualify explicit recovery after a missed full-suite slot",
  "trips": []
}
---

# [#133] Qualify explicit recovery after a missed full-suite slot

[Issue](https://github.com/kburson/aitm/issues/323)

Parent #133. Required predecessor #294, delivered. Rank 150, 4 implementation agent-hours, M, P2.

Authenticate the missed current production 03:47 UTC full-suite slot with a read-only protected-source and GitHub provider capture. On a disposable native GitHub protected default target, intentionally miss a separate rehearsal window and qualify a separately authorized operator dispatch. Run the exact full production scheduled-suite scope at a pinned protected production SHA. Reconcile run/attempt, workflow, target, issuance, ordered inventories and full report phases, native child witnesses, timing, and published evidence against independent GitHub reads and collected test outcomes. Fail closed for absent or late slots, a pending or red result, missing or foreign evidence, stale/moved targets, wrong events and supersession/replay.

Keep the simulated incident hold active until the operator explicitly acknowledges still-current verified evidence. Retain live records, clearly labeled replay controls, reproducibility instructions and an independently signed exact-evidence review. Production stays read-only apart from issue, board and planning records. The production diagnostic dispatch provides no recovery eligibility. #103 remains authoritative and production cutover requires separate explicit owner approval.

[Independently accepted #294 decision](https://github.com/kburson/aitm/blob/6d2a29fdfcef865c6769bfefe1cc07ddc628302f/.aitm/stories/002/294/plan/2026-11-15-294-cutover-and-rollback-plan.md).

## Pickup

[Verified native Dev state, rank and dependencies](plan/start.json).

## Rehearsal plan

[Scope and acceptance cases](plan/2026-11-15-323-missed-slot-recovery-plan.md).

## Evidence submitted for independent review

[Rehearsal results](plan/2026-11-15-323-missed-slot-recovery-results.md) · [Qualification summary](plan/qualification-summary.json) · [Raw GitHub evidence](plan/rehearsal-evidence.zip) · [Reproduction](plan/reproduction.md) · [Exact subject hashes](plan/SHA256SUMS).

Native Project readbacks record Test and In review before disposition.

## Independent acceptance

The [signed independent review](plan/missed-slot-recovery-review.md) accepts the exact disposable recovery. The production slot remains incomplete and #103 remains authoritative. [Delivered decision](plan/delivery.json).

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

