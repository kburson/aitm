---
{
  "blocked-by": [],
  "blocking": [
    139
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/serial-baseline.md",
    "attachments/timing/133-native-progress-20261116-138.json",
    "design/pin-serial-baseline-design.md",
    "design/reviews/sar-2026-11-10-leaf-design/author-response-1.md",
    "design/reviews/sar-2026-11-10-leaf-design/patch-000.diff",
    "design/reviews/sar-2026-11-10-leaf-design/patch-001.diff",
    "design/reviews/sar-2026-11-10-leaf-design/review-manifest.md",
    "design/reviews/sar-2026-11-10-leaf-design/reviewer-response-1.md",
    "design/reviews/spr-2026-11-10-leaf-design/author-response-1.md",
    "design/reviews/spr-2026-11-10-leaf-design/patch-000.diff",
    "design/reviews/spr-2026-11-10-leaf-design/patch-001.diff",
    "design/reviews/spr-2026-11-10-leaf-design/review-manifest.md",
    "design/reviews/spr-2026-11-10-leaf-design/reviewer-response-1.md",
    "design/reviews/xpr-2026-11-10-leaf-design/author-response-1.md",
    "design/reviews/xpr-2026-11-10-leaf-design/author-response-2.md",
    "design/reviews/xpr-2026-11-10-leaf-design/native/spec/2026-11-10-pin-serial-baseline-design-review-207875068d6dee69f700fcbc2b3b4131/review-207875068d6dee69f700fcbc2b3b4131-author-response-1.md",
    "design/reviews/xpr-2026-11-10-leaf-design/native/spec/2026-11-10-pin-serial-baseline-design-review-207875068d6dee69f700fcbc2b3b4131/review-207875068d6dee69f700fcbc2b3b4131-review-manifest.md",
    "design/reviews/xpr-2026-11-10-leaf-design/native/spec/2026-11-10-pin-serial-baseline-design-review-207875068d6dee69f700fcbc2b3b4131/review-207875068d6dee69f700fcbc2b3b4131-reviewer-response-1.md",
    "design/reviews/xpr-2026-11-10-leaf-design/native/spec/2026-11-10-pin-serial-baseline-design-review-207875068d6dee69f700fcbc2b3b4131/review-207875068d6dee69f700fcbc2b3b4131-reviewer-response-2.md",
    "design/reviews/xpr-2026-11-10-leaf-design/patch-000.diff",
    "design/reviews/xpr-2026-11-10-leaf-design/patch-001.diff",
    "design/reviews/xpr-2026-11-10-leaf-design/patch-002.diff",
    "design/reviews/xpr-2026-11-10-leaf-design/read-audit-round-1.json",
    "design/reviews/xpr-2026-11-10-leaf-design/read-audit-round-2.json",
    "design/reviews/xpr-2026-11-10-leaf-design/retrieval-audit.md",
    "design/reviews/xpr-2026-11-10-leaf-design/review-instructions.md",
    "design/reviews/xpr-2026-11-10-leaf-design/review-manifest.md",
    "design/reviews/xpr-2026-11-10-leaf-design/reviewer-response-1.md",
    "design/reviews/xpr-2026-11-10-leaf-design/reviewer-response-2.md",
    "plan/2026-11-10-138-jit.md",
    "plan/2026-11-10-138-pin-serial-baseline.md",
    "plan/closure-receipt.json",
    "plan/delivery-checklist.md",
    "plan/delivery-receipt.json",
    "plan/hosted-test-28db19ee8415.json",
    "plan/owner-disposition-28db19ee8415.json",
    "plan/premerge-verified.json",
    "plan/reviews/spr-2026-11-10-jit/author-response-1.md",
    "plan/reviews/spr-2026-11-10-jit/author-response-2.md",
    "plan/reviews/spr-2026-11-10-jit/jit-patch-000.diff",
    "plan/reviews/spr-2026-11-10-jit/jit-patch-001.diff",
    "plan/reviews/spr-2026-11-10-jit/jit-patch-002.diff",
    "plan/reviews/spr-2026-11-10-jit/plan-patch-000.diff",
    "plan/reviews/spr-2026-11-10-jit/plan-patch-001.diff",
    "plan/reviews/spr-2026-11-10-jit/plan-patch-002.diff",
    "plan/reviews/spr-2026-11-10-jit/review-manifest.md",
    "plan/reviews/spr-2026-11-10-jit/reviewer-response-1.md",
    "plan/reviews/spr-2026-11-10-jit/reviewer-response-2.md",
    "plan/source-review-attempt-1.md",
    "plan/source-review-attempt-2.md",
    "plan/verifier-hold-28db19ee8415.json",
    "plan/verifier-pass-28db19ee8415.json",
    "retro/2026-11-10-138-implementer-retrospective.md"
  ],
  "id": 138,
  "issue": "https://github.com/kburson/aitm/issues/138",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133 T01] Pin the serial baseline",
  "trips": []
}
---

# [#133 T01] Pin the serial baseline

[Issue](https://github.com/kburson/aitm/issues/138)

[GitHub issue #138](https://github.com/kburson/aitm/issues/138) · [Parent #133](../133/story.md) · [Exact accepted plan section](https://github.com/kburson/aitm/blob/dbe0d68b3e7b977c9fbf51e26d9ae8c6f629af84/.aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md#L172)

**Required predecessors** None.

The planning estimate is 2.5 implementation agent-hours.
Recheck it at the leaf's own refinement and JIT. The parent plan
defines this leaf's boundaries. Its own applicable design, plan, JIT,
dependency proof, and implementation authority govern pickup.

## Accepted plan excerpt

### T01. Pin the serial baseline — 2.5h, P1, no predecessor

**Owns** `tools/ci/tia/baseline.py`, `test_tia_baseline.py`, and the
sanitized baseline report. **Interface**
`build_baseline(verified_ci103, timings) -> Baseline`.

- [ ] Pin a green exact #103 trunk and PR candidate, package/CI helper
  inventories, coverage and child evidence, lock and toolchain. Use
  existing #103 verification and outcome custody. This comparison
  baseline cannot authorize the future gate. Retain
  cold and warm runs, with time and runner scope recorded separately.
- [ ] Make `test_baseline_rejects_mixed_attempts` fail first, then
  verify with V(baseline). A base/shard from another attempt cannot
  qualify; both timing samples retain actual measurements or Unknown.

## Accepted leaf design

[Exact design](design/pin-serial-baseline-design.md) · `sha256:d080652606e1e177c4c79c5a9c17a98cdaf5ef8d38ce641f4b55ff89ac0efa0b`.

[SAR](design/reviews/sar-2026-11-10-leaf-design/review-manifest.md) ·
[Independent SPR](design/reviews/spr-2026-11-10-leaf-design/review-manifest.md) ·
[Native XPR](design/reviews/xpr-2026-11-10-leaf-design/review-manifest.md).

## Refined scope and pickup boundary

Accepted own design at `sha256:d080652606e1e177c4c79c5a9c17a98cdaf5ef8d38ce641f4b55ff89ac0efa0b`.
Refine estimate **2.5 implementation agent-hours**, size S,
priority P1. Existing qualified #103 evidence is available. Work is limited to comparing exact attempts, projecting timing evidence, and the focused tests.

GitHub readback confirmed the parent in Dev, no inbound blockers, and
this leaf in Ready for Planning. Reserve an isolated source worktree
on `codex/aitm-138-serial-baseline` at pickup. This leaf owns
`tools/ci/tia/baseline.py` and `tools/ci/tests/test_tia_baseline.py`. These
paths are disjoint from [#140](../140/story.md). Keep the
existing shared CI workflow and gate policy as read-only inputs.
Both leaves can be planned and implemented concurrently after their
own plan, JIT, and implementation authority. If another merge advances
trunk, requalify the affected PR's exact base/head and required review.

## Accepted Plan and JIT

[Implementation plan](plan/2026-11-10-138-pin-serial-baseline.md) · [JIT pickup](plan/2026-11-10-138-jit.md) ·
[Scoped independent SPR](plan/reviews/spr-2026-11-10-jit/review-manifest.md).

Planning is complete for intended attempt 1 on trunk `d769b3169724eeb9ef4b4aee47d3ab4c4489072d`.
The reviewed JIT pins the exact code baseline and delivery coverage.
The estimate remains **2.5 implementation agent-hours**, size S, P1.
The story remains in Planning. Before Develop, recheck applicability
and reserve the declared source worktree under separate authorization.

## Attempt 1

Authorized implementation on `codex/aitm-138-serial-baseline` from trunk `d769b3169724eeb9ef4b4aee47d3ab4c4489072d`. Worktree `aitm-138-dev`, implementer `codex-collaboration:/root/impl138`, closure owner Codex coordinator. Stop before merge.

## Delivery and closure

[Delivery proof](plan/delivery-receipt.json) · [Original implementer sign-off](retro/2026-11-10-138-implementer-retrospective.md) · [Closure readback](plan/closure-receipt.json).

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
    "label": "Refine",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "refine",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Ready for Plan",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "ready-for-plan",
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

