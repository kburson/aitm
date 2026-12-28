---
{
  "blocked-by": [
    115,
    120,
    304
  ],
  "blocking": [
    121,
    329
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/full-auto-metadata-inventory-develop-1-326.json",
    "attachments/timing/full-auto-metadata-inventory-refine-1-326.json",
    "attachments/timing/full-auto-metadata-inventory-source-recovery-1-326.json",
    "plan/2026-11-15-326-metadata-inventory-jit.md",
    "plan/2026-11-15-326-metadata-inventory-refine.md",
    "plan/compatible-develop-base.txt",
    "plan/exact-open-audits.json",
    "plan/legacy-body-pins.txt",
    "plan/measured-actual.json",
    "plan/metadata-inventory-independent-jit-receipt.json",
    "plan/metadata-inventory-independent-jit.md",
    "plan/metadata-inventory-independent-refine-receipt.json",
    "plan/metadata-inventory-independent-refine.md",
    "plan/metadata-inventory-independent-source-r1-receipt.json",
    "plan/metadata-inventory-independent-source-r1.md",
    "plan/metadata-inventory-independent-source-r2-receipt.json",
    "plan/metadata-inventory-independent-source-r2.md",
    "plan/metadata-inventory-local-test.json",
    "plan/metadata-inventory-native-close.json",
    "plan/metadata-inventory-project-develop.json",
    "plan/metadata-inventory-project-planning.json",
    "plan/metadata-inventory-project-refine-passed.json",
    "plan/metadata-inventory-project-refine.json",
    "plan/metadata-inventory-project-source-r1.json",
    "plan/metadata-inventory-project-source-r2.json",
    "plan/metadata-inventory-project-source-recovery-test.json",
    "plan/metadata-inventory-signed-hosted-r1.json",
    "plan/metadata-inventory-signed-hosted-r2.json",
    "plan/metadata-inventory-source-recovery-candidate.json",
    "plan/metadata-inventory-source-recovery-local-test.json",
    "plan/metadata-inventory-verified-delivery.json",
    "plan/parked-before-grok-checkpoint.json",
    "plan/producer-test-board.json",
    "plan/refine-actual.json",
    "plan/reviews/archived-review-token-counts.json"
  ],
  "id": 326,
  "issue": "https://github.com/kburson/aitm/issues/326",
  "kind": "story",
  "origin": ".aitm/stories/001/121/plan/2026-11-15-121-watch-inventory-coordinator-split-r2.md",
  "parent": 100,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[M11b] Authenticate sources through a shared metadata inventory",
  "trips": []
}
---

# [M11b] Authenticate sources through a shared metadata inventory

[Issue](https://github.com/kburson/aitm/issues/326)

[Native issue #326](https://github.com/kburson/aitm/issues/326) · [Epic #100](../../001/100/story.md) · [Accepted M11 amendment](../../001/121/plan/2026-11-15-121-watch-inventory-coordinator-split-r2.md)

Rank 247.5 and provisional Estimate 3.5 implementation hours. Complete the independent Refine and JIT before Develop. The existing signed Test, independent source review, verified delivery and native Close apply.

## Refine

Verified #115, #120 and #304 Close and the M11b split release this leaf at Rank 247.5. [Independent refinement packet](plan/2026-11-15-326-metadata-inventory-refine.md).

Independent Refine accepted the six-file inventory scope at 3.5 implementation hours. [Refine receipt](plan/metadata-inventory-independent-refine-receipt.json).

[Exact JIT](plan/2026-11-15-326-metadata-inventory-jit.md) is submitted for independent acceptance.

## Develop

Independent JIT passed. Develop starts on the verified compatible watcher delivery. [JIT receipt](plan/metadata-inventory-independent-jit-receipt.json).

## Test

Actual native and Grok selected-read audits found zero opens of unchanged parked siblings. Changed transcripts and a changed Grok origin witness forced reauthentication. The existing journal entry exercised the same explicit cycle. The exact candidate passed 1,424 locked local tests. [Test proof](plan/metadata-inventory-local-test.json) · [PR #328](https://github.com/kburson/aitm/pull/328).

## Independent source

The exact selected-source inventory passed signed Test. Independent source returned **HOLD**. [Signed Test](plan/metadata-inventory-signed-hosted-r1.json) · [Source receipt](plan/metadata-inventory-independent-source-r1-receipt.json).

## Source recovery

Test-only proof now covers root and nested-directory supersession, inventory reuse and current key refusal, and exact Grok descriptor-relative opens. [Exact candidate](plan/metadata-inventory-source-recovery-candidate.json).

## Independent source recovery

The exact selected-source inventory passed signed Test. Independent source returned **PASS**. [Signed Test](plan/metadata-inventory-signed-hosted-r2.json) · [Source receipt](plan/metadata-inventory-independent-source-r2-receipt.json).

## Close

PR #328 merged to trunk after signed hosted Test and independent source review. Native state is Closed Completed and the Project is Done. [Delivery](plan/metadata-inventory-verified-delivery.json) · [Native Close](plan/metadata-inventory-native-close.json).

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

