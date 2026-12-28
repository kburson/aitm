---
{
  "blocked-by": [
    300
  ],
  "blocking": [
    119
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/full-auto-m09-measured-310.json",
    "attachments/timing/full-auto-m09-source-recovery-310.json",
    "plan/2026-11-15-310-journal-publication-jit-r2.md",
    "plan/2026-11-15-310-journal-publication-jit.md",
    "plan/2026-11-15-310-journal-publication-refine.md",
    "plan/develop-board.json",
    "plan/independent-jit-r1-receipt.json",
    "plan/independent-jit-r1.md",
    "plan/independent-jit-r2-receipt.json",
    "plan/independent-jit-r2.md",
    "plan/independent-refine-r1-receipt.json",
    "plan/independent-refine-r1.md",
    "plan/local-publication-test.json",
    "plan/native-split-readback.json",
    "plan/planning-board.json",
    "plan/project-m09-partial-actual.json",
    "plan/project-publication-test.json",
    "plan/publication-exact-tested-synthetic-merge.json",
    "plan/publication-independent-source-r1-receipt.json",
    "plan/publication-independent-source-r1.md",
    "plan/publication-independent-source-r2-receipt.json",
    "plan/publication-independent-source-r2.md",
    "plan/publication-measured-actual.json",
    "plan/publication-native-close.json",
    "plan/publication-recovery-test-board.json",
    "plan/publication-signed-hosted-r1.json",
    "plan/publication-signed-hosted-r2.json",
    "plan/publication-signed-inventory.json",
    "plan/publication-source-actual-board.json",
    "plan/publication-source-r1-board.json",
    "plan/publication-verified-delivery.json",
    "plan/refine-board.json",
    "plan/reviews/archived-review-token-counts.json"
  ],
  "id": 310,
  "issue": "https://github.com/kburson/aitm/issues/310",
  "kind": "story",
  "origin": ".aitm/stories/001/119/plan/2026-11-15-119-destination-writes-split.md",
  "parent": 100,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "Create verified journal-only publication candidates",
  "trips": []
}
---

# Create verified journal-only publication candidates

[Issue](https://github.com/kburson/aitm/issues/310)

Project 24 Rank 229.9. Implement the M09a contract from the [accepted split](../../001/119/plan/2026-11-15-119-destination-writes-split.md), independently reviewed at the exact linked revision. The implementation estimate of 1.25 hours is provisional pending independent Refine and JIT. The existing recovery fence remains #122.

## Independent Refine

Passed at 1.25 implementation hours. JIT will freeze complete committed row identity and verify candidate isolation. [Verdict](plan/independent-refine-r1.md).

## Independent JIT

Recovery passed at 1.25 implementation hours. The exact plan pins the journal SQL, schema gates and non-persisted identities. [Verdict](plan/independent-jit-r2.md).

## Local Test

Exact locked validation passed for the read-only candidate and destination-isolation path. [Evidence](plan/local-publication-test.json).

## Independent source and recovery

Initial source review held on tests for future schema, full-row substitution and noncanonical-but-decodable stored bytes. The updated test-only candidate returned to Test. [Initial source receipt](plan/publication-independent-source-r1-receipt.json).

## Exact recovery

The refusal tests passed on the exact local and signed hosted candidate. Independent source recovery returned **PASS**. [Source receipt](plan/publication-independent-source-r2-receipt.json) · [Signed Test](plan/publication-signed-hosted-r2.json).

## Close

PR #311 merged to trunk after signed Test and independent source review. The native issue is Closed Completed and the Project is Done. The #119 prerequisites now read as closed. [Delivery](plan/publication-verified-delivery.json) · [Native Close](plan/publication-native-close.json).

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

