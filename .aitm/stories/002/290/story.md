---
{
  "blocked-by": [
    148,
    285,
    289
  ],
  "blocking": [
    293
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/133-native-progress-20261116-290.json",
    "plan/2026-11-15-290-benchmark-results.md",
    "plan/2026-11-15-290-full-suite-benchmark-plan.md",
    "plan/2026-11-15-290-isolated-worker-checkpoint.md",
    "plan/benchmark-readout.json",
    "plan/benchmark-review.md",
    "plan/closure-receipt.json",
    "plan/delivery.json",
    "plan/exact-source-check.json",
    "plan/first-layout-affected.txt",
    "plan/first-layout-diagnostics.md",
    "plan/first-worker-ancestor-events.jsonl",
    "plan/isolated-workers-3-cold.json",
    "plan/isolated-workers-3-warm.json",
    "plan/reproduce.md",
    "plan/workload.json"
  ],
  "id": 290,
  "issue": "https://github.com/kburson/aitm/issues/290",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/2026-11-14-133-behavior-driven-validation-plan.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133] Benchmark full-suite execution above 3,000 tests",
  "trips": []
}
---

# [#133] Benchmark full-suite execution above 3,000 tests

[Issue](https://github.com/kburson/aitm/issues/290)

Parent #133. Rank 120.

Benchmark the full reference above 3,000 with representative workload composition, first comparing private parallel workers and then duration-balanced hosted shards if helpful. Reconcile exact inventory, outcomes, coverage and required native children. Publish cold/warm timing and queue costs.

[Reviewed epic plan](../../001/133/plan/2026-11-14-133-behavior-driven-validation-plan.md). #103 governs production.

## Benchmark plan

[Measurement plan](plan/2026-11-15-290-full-suite-benchmark-plan.md) pins the source, workload composition and evidence required for comparison.

## Benchmark implementation and layout diagnostics

[Harness](plan/benchmark.py) · [Fixed workload](plan/workload.json) · [First-layout diagnosis and retained trace](plan/first-layout-diagnostics.md). The corrected isolated matrix is running.

## Isolated worker checkpoint

[Measured cold and warm worker runs](plan/2026-11-15-290-isolated-worker-checkpoint.md) passed all assignments. Serial reference and final comparison are in progress.

## Reviewed benchmark result

[Measured comparison](plan/2026-11-15-290-benchmark-results.md) · [Exact readout](plan/benchmark-readout.json) · [Retained evidence](plan/benchmark-evidence.zip) · [Signed independent review](plan/benchmark-review.md) · [Reproduction](plan/reproduce.md).

Three local workers measured a 2.64× speedup across the two layouts on the 3,020-assignment projected workload. All test phases and native child evidence reconciled. Hosted fast-path qualification remains work for #293.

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

