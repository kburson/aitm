---
{
  "blocked-by": [
    252,
    258,
    1383,
    1386
  ],
  "blocking": [
    259,
    260
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 257,
  "issue": "https://github.com/kburson/aitm/issues/257",
  "kind": "story",
  "origin": ".aitm/stories/002/247/plan/2026-11-11-247-m6-viewer-decomposition.md",
  "parent": 1380,
  "schema": "aitm.story/v1",
  "state": "backlog",
  "title": "[M6 V11] Qualify timing replay and board-to-view parity",
  "trips": []
}
---

# [M6 V11] Qualify timing replay and board-to-view parity

[Issue](https://github.com/kburson/aitm/issues/257)

Parent #1380 · Rank 60 within parent · 3.5 estimated agent-hours · P2

Direct prerequisites — #252, #258, #1383, #1386. Parent admission also applies.

Declare the supported timing path from #229 or #228 at pickup. Retain unsupported scope explicitly.

## Acceptance criteria

- [ ] Compare direct, descendant and inclusive Actual and wait/elapsed scope against the same pinned approved view and verified board values. Include #227 shared fixtures and #139 pilot as preserved historical inputs.
- [ ] Verify independent timing freshness when usage is absent, scoped unsupported evidence, exact decimal board rounding and live authorized readback. Keep pricing outside timing parity.
- [ ] Prove stable pinned replay and document differences attributable to scope or watermark.

Require an independently reviewed and accepted item-specific JIT implementation plan at pickup. Recheck source, prerequisites, scope, file ownership and estimate then.

## Timing parity after #522

Use the versioned #1199 contract and the private evidence from #1208, #1209 and #1210 when qualifying the selected M6 path. Keep #1171 hosting restrictions and the existing prerequisites. Recheck the preliminary estimate at pickup.

- [ ] Compare Actual in delivery hours and Agent Effort in agent-hours separately at the same cutoff. Show gross request-to-report time, documented user-only pauses, parked and reopened gaps, final validation after issue closure and overlapping CI. Compare elapsed time once across concurrent work and sum verified engagement per actor.
- [ ] Replay six sequential one-hour workers, six concurrent workers and a concurrent half-hour coordinator. Verify 6 h / 6 agent-hours, 1 h / 6 agent-hours and 1 h / 6.5 agent-hours respectively. Include staged handoffs and a shared #522-style batch with unknown child attribution.
- [ ] Verify unit, basis, coverage, freshness and four-decimal rounding per measure across source, board and viewer. Preserve historical Delivery v1, reconstructed windows and placeholders with distinct labels. Hold invalid comparisons and zero-denominator concurrency. Missing pricing must leave timing intact.
- [ ] Retain sanitized side-by-side readback and explain every discrepancy. Local fixture replay does not satisfy the separately authorized hosted parity check.

## #1199 controlled fixture handoff

Replay the [timing and overlap cases](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1210/plan/qualification.md#controls-and-fixture-handoff) with the [pinned worksheet tests](https://github.com/kburson/aitm/blob/0edce47af26f6db957664cc97a36cd3062af9ca2/packages/aitm-core/tests/unit/test_metrics_qualification.py), [controlled board mapping](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1208/plan/projection.md) and [private viewer demo](https://github.com/kburson/aitm/blob/0edce47af26f6db957664cc97a36cd3062af9ca2/packages/aitm-viewer/README.md#private-metrics-v2). Compare the six-worker matrix and the shared batch separately. A shared parent duration provides no verified child split. These controls leave live qualification and hosted parity pending.

No activation or release grant. Recheck scope, authorization, estimate, validation and dependencies in an independently accepted item-specific plan before implementation.

[Reviewed product order and acceptance](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-21-viewer-delivery.md)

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

