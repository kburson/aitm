---
{
  "blocked-by": [],
  "blocking": [
    866
  ],
  "children": [
    645,
    646,
    647,
    648,
    649,
    650,
    651,
    652,
    653,
    654,
    655,
    656,
    657,
    658,
    659,
    660,
    661,
    662,
    663,
    664,
    665,
    666,
    667,
    668,
    669,
    670,
    671,
    672,
    673,
    674,
    675,
    676,
    677,
    678,
    679,
    680,
    681,
    682,
    683,
    684,
    685,
    686,
    687,
    688,
    689,
    690,
    691,
    692,
    693,
    694,
    695,
    696,
    733,
    742,
    752,
    755,
    757,
    762,
    763,
    764,
    769,
    770,
    772,
    777,
    778,
    779,
    780,
    781,
    782,
    783,
    784,
    786,
    795,
    796,
    797,
    798,
    799,
    800,
    801,
    802,
    811,
    812,
    813,
    817,
    818,
    819,
    820,
    825,
    826,
    827,
    828,
    829,
    830,
    831,
    832,
    833,
    834,
    836,
    837,
    839
  ],
  "estimate": null,
  "expansions": [],
  "files": [
    "design/external-interface-contracts.md",
    "design/reviews/acceptance-final.json",
    "design/reviews/acceptance.json",
    "design/reviews/sar-final.md",
    "design/reviews/sar.md",
    "design/reviews/spr-final.md",
    "design/reviews/spr.md",
    "design/reviews/xpr-final.md",
    "design/reviews/xpr-original-findings.md",
    "design/reviews/xpr.md",
    "plan/aggregate-children.json",
    "plan/aggregate-review.md",
    "plan/implementation-plan.md",
    "retro/delivery.md"
  ],
  "id": 642,
  "issue": "https://github.com/kburson/aitm/issues/642",
  "kind": "epic",
  "origin": ".aitm/stories/006/642/story.md",
  "parent": null,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "External interface adapters and contract tests",
  "trips": []
}
---

# External interface adapters and contract tests

[Issue](https://github.com/kburson/aitm/issues/642)

[Accepted design](design/external-interface-contracts.md) · [Exact review evidence](design/reviews/acceptance-final.json) · [Final design PR](https://github.com/kburson/aitm/pull/644) · [Implementation plan](plan/implementation-plan.md)

SAR, SPR and cross-provider peer review accepted the same design bytes. The reviews carry declared session assurance. This coordination record owns planning and collection-level completion. Each implementation story has its own trunk PR.

The plan defines 105 direct-to-trunk implementation stories. All carry the shared [collection label](https://github.com/kburson/aitm/issues?q=is%3Aissue+label%3Aexternal-interface-contracts), Project P2, and assignee `kburson`.

Rollout started with [inventory story #646](https://github.com/kburson/aitm/issues/646).

[Aggregate delivery sign-off](retro/delivery.md) verifies every direct child and links the final qualification delivery.

<details><summary>State history</summary>

```json
[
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

