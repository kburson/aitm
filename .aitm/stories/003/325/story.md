---
{
  "blocked-by": [
    120
  ],
  "blocking": [
    121
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/full-auto-native-watch-develop-1-325.json",
    "attachments/timing/full-auto-native-watch-owner-retirement-1-325.json",
    "attachments/timing/full-auto-native-watch-refine-1-325.json",
    "plan/2026-11-15-325-native-watch-jit.md",
    "plan/2026-11-15-325-native-watch-refine.md",
    "plan/exact-linux-native.json",
    "plan/jit-probe-darwin.json",
    "plan/jit-probe-linux.json",
    "plan/measured-actual.json",
    "plan/native-watch-independent-jit-receipt.json",
    "plan/native-watch-independent-jit.md",
    "plan/native-watch-independent-refine-receipt.json",
    "plan/native-watch-independent-refine.md",
    "plan/native-watch-independent-source-r1-receipt.json",
    "plan/native-watch-independent-source-r1.md",
    "plan/native-watch-local-test.json",
    "plan/native-watch-native-close.json",
    "plan/native-watch-owner-retirement-local-test.json",
    "plan/native-watch-project-develop.json",
    "plan/native-watch-project-planning.json",
    "plan/native-watch-project-refine.json",
    "plan/native-watch-project-source-r1.json",
    "plan/native-watch-signed-hosted-r1.json",
    "plan/native-watch-verified-delivery.json",
    "plan/owner-retirement-exact-linux-native.json",
    "plan/owner-retirement-project-test.json",
    "plan/producer-test-board.json",
    "plan/refine-actual.json",
    "plan/reviews/archived-review-token-counts.json",
    "plan/scan-directory-darwin.json",
    "plan/scan-directory-linux.json",
    "plan/two-native-backends-checkpoint.json"
  ],
  "id": 325,
  "issue": "https://github.com/kburson/aitm/issues/325",
  "kind": "story",
  "origin": ".aitm/stories/001/121/plan/2026-11-15-121-watch-inventory-coordinator-split-r2.md",
  "parent": 100,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[M11a] Own native root watch resources and overflow hints",
  "trips": []
}
---

# [M11a] Own native root watch resources and overflow hints

[Issue](https://github.com/kburson/aitm/issues/325)

[Native issue #325](https://github.com/kburson/aitm/issues/325) · [Epic #100](../../001/100/story.md) · [Accepted M11 amendment](../../001/121/plan/2026-11-15-121-watch-inventory-coordinator-split-r2.md)

Rank 245 and provisional Estimate 3 implementation hours. Complete the independent Refine and JIT before Develop. The existing signed Test, independent source review, verified delivery and native Close apply.

## Refine

Verified #120 Close and the M11a split release this leaf at Rank 245. [Independent refinement packet](plan/2026-11-15-325-native-watch-refine.md).

Independent Refine passed at 3.0 implementation hours. [Refine receipt](plan/native-watch-independent-refine-receipt.json) · [Exact JIT packet](plan/2026-11-15-325-native-watch-jit.md).

## Develop

Independent JIT passed. [Signed-off plan boundary](plan/native-watch-independent-jit-receipt.json).

## Test

Both native watchers delivered events and retired their resources. Linux proved actual overflow and recovery. Both host groups proved zero transcript payload opens. The exact candidate passed 1,409 locked local tests. [Test proof](plan/native-watch-local-test.json) · [PR #327](https://github.com/kburson/aitm/pull/327).

The Darwin watcher now retires its native owner after the last authorized root is lost. The corrected exact candidate passed 1,410 locked local tests. [Corrected Test proof](plan/native-watch-owner-retirement-local-test.json).

## Independent source

The exact dormant native watcher passed signed Test. Independent source returned **PASS**. [Signed Test](plan/native-watch-signed-hosted-r1.json) · [Source receipt](plan/native-watch-independent-source-r1-receipt.json).

## Close

PR #327 merged to trunk after signed hosted Test and independent source review. Native state is Closed Completed and the Project is Done. [Delivery](plan/native-watch-verified-delivery.json) · [Native Close](plan/native-watch-native-close.json).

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

