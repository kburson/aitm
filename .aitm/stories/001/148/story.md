---
{
  "blocked-by": [
    139
  ],
  "blocking": [
    149,
    290
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/133-native-progress-20261116-148.json",
    "plan/2026-11-13-148-advisory-shard-plan.md",
    "plan/closure-receipt.json",
    "plan/delivery.json",
    "plan/hosted-attempt-1.json",
    "plan/hosted-signature.json",
    "plan/premerge-rules.json",
    "plan/premerge-verifier.json",
    "plan/reviews/148-plan-review.md",
    "plan/reviews/formal-review.md",
    "plan/tree-disposition.json",
    "plan/trusted-verifier.json",
    "retro/2026-11-13-148-implementer-retrospective.md"
  ],
  "id": 148,
  "issue": "https://github.com/kburson/aitm/issues/148",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133 T11] Plan isolated test shards",
  "trips": []
}
---

# [#133 T11] Plan isolated test shards

[Issue](https://github.com/kburson/aitm/issues/148)

[GitHub issue #148](https://github.com/kburson/aitm/issues/148) · [Parent #133](../133/story.md) · [Exact accepted plan section](https://github.com/kburson/aitm/blob/dbe0d68b3e7b977c9fbf51e26d9ae8c6f629af84/.aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md#L336)

**Required predecessor** [T02 #139](../139/story.md).

The planning estimate is 3 implementation agent-hours.
Recheck it at the leaf's own refinement and JIT. The parent plan
defines this leaf's boundaries. Its own applicable design, plan, JIT,
dependency proof, and implementation authority govern pickup.

## Accepted plan excerpt

### T11. Assign isolated test shards — 3h, P2, T02/T08

**Owns** `tools/ci/tia/shards.py`, `test_tia_shards.py`.
**Interface** `assign(collection, inventory, selection, durations, limits) -> ShardPlan`.

- [ ] `test_balancing_keeps_isolation_group` keeps APFS and process
  groups intact, deterministically places ties, and verifies a
  disjoint exact union by package, lane and platform.
- [ ] Assign only compatible groups; an absent required runner holds
  the gate. Start with a maximum of two independent jobs per package
  and lane as an experimental setting. T35 owns retuning from
  observed queue and setup costs. V(shards)
  passes for unknown durations, zero selection and reruns.

## Current scope

Deliver advisory shard assignments from the supplied versioned T02 inventory and exact keys. Validate lanes and isolation groups, and prove a stable, exact disjoint union. [Current replan](../133/plan/2026-11-12-133-advisory-and-qualification-replan.md).

## Pickup order

Rank 60 pickup is blocked by owner sequencing until Rank 50 #146 is resolved. [Rank order](../../001/133/plan/2026-11-12-133-rank-order.md).

## Rank 60 advisory pickup

The Rank 50 replacement is recorded. The prior Rank 60 pickup hold has ended. Keep the existing advisory scope and completed prerequisite #139. [Replan](https://github.com/kburson/aitm/blob/62b2c5f5af388a1b889c8440d91bc89a365effbd/.aitm/stories/001/133/plan/2026-11-12-133-ci-warning-manual-recovery-replan.md).

## Advisory pickup

[Plan](plan/2026-11-13-148-advisory-shard-plan.md) · [Independent plan review](plan/reviews/148-plan-review.md).

## Exact candidate and review

[Trusted #103 verifier](plan/trusted-verifier.json) · [Signed review](plan/reviews/formal-review.md).

## Delivery

[Verified exact-tree delivery](plan/delivery.json) · [Pre-merge #103 verifier](plan/premerge-verifier.json).

## Closure

[Verified closure receipt](plan/closure-receipt.json).

## Implementer sign-off

[Signed retrospective](retro/2026-11-13-148-implementer-retrospective.md).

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

