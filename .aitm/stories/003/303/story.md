---
{
  "blocked-by": [
    210
  ],
  "blocking": [
    119,
    129,
    300,
    304
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/full-auto-qualified-profile-close-1-303.json",
    "attachments/timing/full-auto-qualified-profile-develop-1-303.json",
    "attachments/timing/full-auto-qualified-profile-jit-1-303.json",
    "attachments/timing/full-auto-qualified-profile-jit-2-303.json",
    "attachments/timing/full-auto-qualified-profile-refine-1-303.json",
    "attachments/timing/full-auto-qualified-profile-refine-2-303.json",
    "attachments/timing/full-auto-qualified-profile-rework-1-303.json",
    "attachments/timing/qualification-close-actual.json",
    "attachments/timing/qualification-retest-actual.json",
    "plan/2026-11-14-303-isolated-source-issuer-amendment.md",
    "plan/2026-11-14-303-qualified-source-profile-refine-r2.md",
    "plan/2026-11-14-303-qualified-source-profile-refine.md",
    "plan/2026-11-14-303-source-qualification-jit-r2.md",
    "plan/2026-11-14-303-source-qualification-jit.md",
    "plan/isolated-source-issuer-amendment-receipt.json",
    "plan/isolated-source-issuer-independent-acceptance.md",
    "plan/project-develop.json",
    "plan/project-jit-r1.json",
    "plan/project-jit-r2.json",
    "plan/project-planning.json",
    "plan/project-refine-actual.json",
    "plan/project-refine.json",
    "plan/project-retest-actual.json",
    "plan/project-review-r2.json",
    "plan/project-review.json",
    "plan/project-test.json",
    "plan/qualification-develop-native.json",
    "plan/qualification-hosted-policy-replay-r2.json",
    "plan/qualification-hosted-policy-replay.json",
    "plan/qualification-independent-source-r1-receipt.json",
    "plan/qualification-independent-source-r1.md",
    "plan/qualification-independent-source-r2-receipt.json",
    "plan/qualification-independent-source-r2.md",
    "plan/qualification-local-retest.json",
    "plan/qualification-local-verification.json",
    "plan/qualification-native-close.json",
    "plan/qualification-signed-hosted-receipt-r2.json",
    "plan/qualification-signed-hosted-receipt.json",
    "plan/qualification-verified-delivery.json",
    "plan/qualified-source-profile-independent-refine-r1.md",
    "plan/qualified-source-profile-independent-refine-r2.md",
    "plan/qualified-source-profile-refine-r2-receipt.json",
    "plan/qualified-source-profile-refine-receipt.json",
    "plan/reviews/archived-review-token-counts.json",
    "plan/source-qualification-independent-jit-r1.md",
    "plan/source-qualification-independent-jit-r2.md",
    "plan/source-qualification-jit-r1-receipt.json",
    "plan/source-qualification-jit-r2-receipt.json"
  ],
  "id": 303,
  "issue": "https://github.com/kburson/aitm/issues/303",
  "kind": "story",
  "origin": ".aitm/stories/003/300/plan/2026-11-14-300-qualified-policy-split.md",
  "parent": 100,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "Enforce closed live-source qualification at approval and reserve",
  "trips": []
}
---

# Enforce closed live-source qualification at approval and reserve

[Issue](https://github.com/kburson/aitm/issues/303)

## M08b6-Release-Profile

Epic #100 first-release approved-source policy and custody prerequisite. Requires closed #210. Directly blocks #300, #119 and #129.

Implement the closed first-release policy contract and enforce it at live source approval, approved-root payload read, prepare and reserve/current retry. The profile has no product-reachable grant path in this leaf. #304 owns the real isolated host and authorization evidence. Deliver a private authenticated source exclusion decision for #300. Preserve history, prior custody, plain refusal, native diagnostics, independent healthy progress and all unchanged qualification gates. Do not implement journal coverage persistence, reporting, shipping a production catalog or cutover.

[Exact split and verification requirements](https://github.com/kburson/aitm/blob/planning/.aitm/stories/003/300/plan/2026-11-14-300-qualified-policy-split.md). Requires independent Refine, JIT, exact signed Test, source review, delivery and Close. Epic #2, C01 and production cutover are excluded.

Project 24 Rank 229.055. [Accepted revision](https://github.com/kburson/aitm/blob/f98161a1728343cf2761fb9317735cd2241c0090/.aitm/stories/003/300/plan/2026-11-14-300-qualified-policy-split.md).

## Independent Refine

Held on missing authenticated provider executable identity and policy generation or revocation source. The accepted split requires independent parent re-acceptance to reassign those inputs. JIT requires a passing Refine. [Review](plan/qualified-source-profile-independent-refine-r1.md).

## Current accepted enforcement scope

Independent acceptance assigned the real issuer to #304. Refine recovery is scoped to the closed policy and writer-local custody contract. [Accepted amendment](https://github.com/kburson/aitm/blob/79aecafe17c5dc0417fd00c2ecd37cdfe3651d58/.aitm/stories/003/303/plan/2026-11-14-303-isolated-source-issuer-amendment.md).

## Independent Refine recovery

Passed at 2.7 implementation hours, with #304 owning real issuer proof. Exact JIT is active. [Review](plan/qualified-source-profile-independent-refine-r2.md).

## Independent JIT attempt 1

The exact plan remains in Planning while the reviewed blockers are addressed. [Review](plan/source-qualification-independent-jit-r1.md).

## Independent JIT attempt 2

Passed on the exact attached plan. Develop follows the current native graph and trunk readback. [Review](plan/source-qualification-independent-jit-r2.md).

## Develop

Exact independent JIT passed and GitHub confirms #210 closed, the current dependency graph and the Dev transition. [Native readback](plan/qualification-develop-native.json).

## Test

The scoped controls and complete locked local validation passed, and https://github.com/kburson/aitm/pull/306 opened against literal trunk. Signed hosted Test and independent source review follow. [Local verification](plan/qualification-local-verification.json) · [Project](plan/project-test.json).

## Review

The exact PR candidate has a trusted signed hosted pass and the raw replay retained every baseline test. Independent source review is active. [Signed receipt](plan/qualification-signed-hosted-receipt.json) · [Policy replay](plan/qualification-hosted-policy-replay.json).

## Independent source review

Held for the reported source findings. The preserved exact hosted pass does not authorize delivery. [Review](plan/qualification-independent-source-r1.md).

## Source-review corrections and retest

The recovery candidate adds tests covering the four source-review findings. Exact PR #306 returned to Test on current trunk. [Local retest](plan/qualification-local-retest.json).

## Exact hosted retest

The corrected candidate passed signed hosted Test and the raw replay of the established policy. Independent source recovery is active. [Signed receipt](plan/qualification-signed-hosted-receipt-r2.json) · [Replay](plan/qualification-hosted-policy-replay-r2.json).

## Independent source review recovery

Passed for the exact signed candidate. Delivery still requires current trunk and merge readback. [Review](plan/qualification-independent-source-r2.md).

## Close

Signed and independently reviewed PR #306 was verified on trunk. GitHub issue state is Closed Completed, Project is Done, and #300's prerequisites are both closed. [Delivery](plan/qualification-verified-delivery.json) · [Native Close](plan/qualification-native-close.json).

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

