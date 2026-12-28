---
{
  "blocked-by": [
    210,
    303
  ],
  "blocking": [
    119,
    129,
    310
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/coverage-close-actual.json",
    "attachments/timing/coverage-retest-actual.json",
    "attachments/timing/full-auto-qualified-coverage-close-1-300.json",
    "attachments/timing/full-auto-qualified-coverage-develop-1-300.json",
    "attachments/timing/full-auto-qualified-coverage-refine-2-300.json",
    "attachments/timing/full-auto-qualified-coverage-rework-1-300.json",
    "attachments/timing/full-auto-qualified-policy-refine-1-300.json",
    "plan/2026-11-14-300-grok-metadata-jit-amendment.md",
    "plan/2026-11-14-300-qualified-journal-coverage-jit-r2.md",
    "plan/2026-11-14-300-qualified-journal-coverage-jit.md",
    "plan/2026-11-14-300-qualified-journal-coverage-refine-r2.md",
    "plan/2026-11-14-300-qualified-policy-split.md",
    "plan/2026-11-14-300-source-qualification-refine.md",
    "plan/control-results.txt",
    "plan/coverage-develop-native.json",
    "plan/coverage-hosted-policy-replay-confirmation.json",
    "plan/coverage-hosted-policy-replay-r2.json",
    "plan/coverage-hosted-policy-replay.json",
    "plan/coverage-independent-source-confirmation-receipt.json",
    "plan/coverage-independent-source-confirmation.md",
    "plan/coverage-independent-source-r1-receipt.json",
    "plan/coverage-independent-source-r1.md",
    "plan/coverage-independent-source-r2-receipt.json",
    "plan/coverage-independent-source-r2.md",
    "plan/coverage-local-canonical-control.json",
    "plan/coverage-local-retest.json",
    "plan/coverage-local-verification.json",
    "plan/coverage-native-close.json",
    "plan/coverage-signed-hosted-receipt-confirmation.json",
    "plan/coverage-signed-hosted-receipt-r2.json",
    "plan/coverage-signed-hosted-receipt.json",
    "plan/coverage-test-actual.json",
    "plan/coverage-verified-delivery.json",
    "plan/project-coverage-jit.json",
    "plan/project-coverage-planning.json",
    "plan/project-coverage-retest-actual.json",
    "plan/project-coverage-test.json",
    "plan/project-entry.json",
    "plan/project-refine.json",
    "plan/project-review-confirmation.json",
    "plan/project-review-r2.json",
    "plan/project-review.json",
    "plan/qualified-coverage-independent-jit-r1.md",
    "plan/qualified-coverage-independent-jit-r2.md",
    "plan/qualified-coverage-independent-refine-r2.md",
    "plan/qualified-coverage-jit-r1-receipt.json",
    "plan/qualified-coverage-jit-r2-receipt.json",
    "plan/qualified-coverage-refine-r2-actual.json",
    "plan/qualified-coverage-refine-r2-receipt.json",
    "plan/qualified-policy-split-review-receipt.json",
    "plan/qualified-policy-split-review.md",
    "plan/qualified-source-independent-refine-r1.md",
    "plan/refine-review-status.json",
    "plan/replacement-refine-actual.json",
    "plan/reviews/archived-review-token-counts.json"
  ],
  "id": 300,
  "issue": "https://github.com/kburson/aitm/issues/300",
  "kind": "story",
  "origin": ".aitm/stories/001/100/plan/2026-11-14-100-qualified-cost-acceptance-r2.md",
  "parent": 100,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "Refuse unqualified sources and retain sanitized coverage evidence",
  "trips": []
}
---

# Refuse unqualified sources and retain sanitized coverage evidence

[Issue](https://github.com/kburson/aitm/issues/300)

## M08b6-Release-Exclusion

Epic #100 first-release source exclusion and coverage prerequisite. Requires closed #210. Directly blocks #119 and #129.

Consume the current writer-derived exclusion decision delivered by #303 and persist the authorized typed journal coverage. #303 owns live-source policy and admission. Excluded live sources may contribute only verified, durable, sanitized journal-only coverage. Preserve prior authorized usage, existing capture holds, cursor and replay. Verify independent qualified progress and fail closed on unknown and stale admission. No synthetic ACK, estimate adjustment, report/export work, signing infrastructure or deployment.

Run independent Refine and JIT, ordinary local tests, signed hosted checks, independent exact-head source review, delivery and Close. Follow the exact source boundary, typed coverage contract and tests in the accepted amendment.

[Exact qualified-cost R2 scope](https://github.com/kburson/aitm/blob/planning/.aitm/stories/001/100/plan/2026-11-14-100-qualified-cost-acceptance-r2.md). Epic #2, C01 and production cutover are excluded.

Project 24 Rank 229.06.

[Independent Refine HOLD](plan/qualified-source-independent-refine-r1.md). Separate the closed profile and authority seam from durable coverage storage under independently re-accepted scope.

## Current release coverage scope

#303 owns live-source policy and admission. #300 owns the authorized typed journal coverage record and migration. Its Refine and JIT bind the exact merged #303 decision type. [Independent acceptance](https://github.com/kburson/aitm/blob/f98161a1728343cf2761fb9317735cd2241c0090/.aitm/stories/003/300/plan/2026-11-14-300-qualified-policy-split.md).

## Journal coverage Refine recovery

Passed independent Refine at 2.5 implementation hours after #303 delivered. The exact JIT covers authority, lazy v6 and ordered custody. [Review](plan/qualified-coverage-independent-refine-r2.md).

## Independent exact JIT

The recovery passed at 3.2 implementation hours. It defines stable policy denial, source metadata revalidation, lease loss and a single lazy migration transaction. [Initial hold](plan/qualified-coverage-independent-jit-r1.md) · [Passing exact review](plan/qualified-coverage-independent-jit-r2.md).

## Develop

Exact JIT passed. Verified both native prerequisites closed and the Project Dev transition. [Native readback](plan/coverage-develop-native.json).

## Test

All locked local product and CLI tests passed on the exact package tree. [PR #308](https://github.com/kburson/aitm/pull/308) is in hosted Test. [Local verification](plan/coverage-local-verification.json).

## Exact hosted Test

The candidate passed signed hosted Test and the raw replay of the established policy. Independent source review is active. [Signed receipt](plan/coverage-signed-hosted-receipt.json) · [Replay](plan/coverage-hosted-policy-replay.json).

## Independent source review

Held for the reported source findings. The preserved exact hosted pass does not authorize delivery. [Review](plan/coverage-independent-source-r1.md).

## Source-review corrections and retest

The recovery candidate adds tests covering the four source-review findings. Exact PR #308 returned to Test on current trunk. [Local retest](plan/coverage-local-retest.json).

## Exact hosted Test

The candidate passed signed hosted Test and the raw replay of the established policy. Independent source recovery is active. [Signed receipt](plan/coverage-signed-hosted-receipt-r2.json) · [Replay](plan/coverage-hosted-policy-replay-r2.json).

## Independent source review recovery

Held for the reported source findings. The preserved exact hosted pass does not authorize delivery. [Review](plan/coverage-independent-source-r2.md).

## Canonical row control and retest

The candidate adds the exact valid-row reconstruction control requested by the source recovery. Further independent review requires explicit authorization. Exact PR #308 returned to Test on current trunk. [Local retest](plan/coverage-local-canonical-control.json).

## Exact hosted Test

The candidate passed signed hosted Test and the raw replay of the established policy. A further independent source review requires explicit authorization. [Signed receipt](plan/coverage-signed-hosted-receipt-confirmation.json) · [Replay](plan/coverage-hosted-policy-replay-confirmation.json).

## Authorized independent source confirmation

Passed for the exact signed candidate. Delivery still requires current trunk and merge readback. [Review](plan/coverage-independent-source-confirmation.md).

## Close

Signed and independently reviewed PR #308 was verified on trunk. GitHub issue state is Closed Completed, Project is Done, and #304 is the next eligible release child by Rank. [Delivery](plan/coverage-verified-delivery.json) · [Native Close](plan/coverage-native-close.json).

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

