---
{
  "blocked-by": [
    303
  ],
  "blocking": [
    121,
    125,
    128,
    129,
    326,
    329
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/full-auto-qualified-issuer-develop-1-304.json",
    "attachments/timing/full-auto-qualified-issuer-jit-1-304.json",
    "attachments/timing/full-auto-qualified-issuer-refine-1-304.json",
    "plan/2026-11-14-304-controlled-source-issuer-jit-r2.md",
    "plan/2026-11-14-304-controlled-source-issuer-jit-r3.md",
    "plan/2026-11-14-304-controlled-source-issuer-jit.md",
    "plan/2026-11-14-304-controlled-source-issuer-refine.md",
    "plan/304-jit-r3-admission-evidence.txt",
    "plan/isolated-issuer-confirmation-exact-base-audit.diff.txt",
    "plan/isolated-issuer-confirmation-native-pilot.json",
    "plan/isolated-issuer-confirmation-producer-review-board.json",
    "plan/isolated-issuer-confirmation-producer-test-board.json",
    "plan/isolated-issuer-confirmation-signed-confirmation-inventory.json",
    "plan/isolated-issuer-confirmation-signed-inventory-selectors.txt.txt",
    "plan/isolated-issuer-exact-confirmation.json",
    "plan/isolated-issuer-exact-final-native-pilot.json",
    "plan/isolated-issuer-final-base-audit.json",
    "plan/isolated-issuer-hosted-policy-replay-r2.json",
    "plan/isolated-issuer-hosted-policy-replay.json",
    "plan/isolated-issuer-independent-jit-r1.md",
    "plan/isolated-issuer-independent-jit-r2.md",
    "plan/isolated-issuer-independent-jit-r3.md",
    "plan/isolated-issuer-independent-refine-r1.md",
    "plan/isolated-issuer-independent-source-r1-receipt.json",
    "plan/isolated-issuer-independent-source-r1.md",
    "plan/isolated-issuer-independent-source-r2-receipt.json",
    "plan/isolated-issuer-independent-source-r2.md",
    "plan/isolated-issuer-independent-source-r3-receipt.json",
    "plan/isolated-issuer-independent-source-r3.md",
    "plan/isolated-issuer-jit-confirmation-draft.json",
    "plan/isolated-issuer-jit-r1-receipt.json",
    "plan/isolated-issuer-jit-r2-receipt.json",
    "plan/isolated-issuer-jit-r3-receipt.json",
    "plan/isolated-issuer-local-recovery.json",
    "plan/isolated-issuer-local-test.json",
    "plan/isolated-issuer-native-close.json",
    "plan/isolated-issuer-refine-actual.json",
    "plan/isolated-issuer-refine-jit-actual.json",
    "plan/isolated-issuer-refine-r1-receipt.json",
    "plan/isolated-issuer-signed-basis-reconciliation.json",
    "plan/isolated-issuer-signed-final-inventory.json",
    "plan/isolated-issuer-signed-hosted-confirmation.json",
    "plan/isolated-issuer-signed-hosted-final.json",
    "plan/isolated-issuer-signed-hosted-receipt-r2.json",
    "plan/isolated-issuer-signed-hosted-receipt.json",
    "plan/isolated-issuer-test-actual.json",
    "plan/isolated-issuer-verified-delivery.json",
    "plan/project-entry.json",
    "plan/project-issuer-develop.json",
    "plan/project-issuer-final-source-review.json",
    "plan/project-issuer-planning.json",
    "plan/project-issuer-refine.json",
    "plan/project-issuer-review-r2.json",
    "plan/project-issuer-review.json",
    "plan/project-issuer-test.json",
    "plan/project-jit-hold.json",
    "plan/reviews/archived-review-token-counts.json"
  ],
  "id": 304,
  "issue": "https://github.com/kburson/aitm/issues/304",
  "kind": "story",
  "origin": ".aitm/stories/003/303/plan/2026-11-14-303-isolated-source-issuer-amendment.md",
  "parent": 100,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "Authenticate controlled live-source qualification on isolated hosts",
  "trips": []
}
---

# Authenticate controlled live-source qualification on isolated hosts

[Issue](https://github.com/kburson/aitm/issues/304)

## M08b6-Isolated-Issuer

Epic #100 first-release controlled qualification issuer. Requires delivered #303. Directly blocks #121, #125, #128 and #129.

Deliver the real isolated qualification authority for the closed policy and decision contract. Verify exact provider executable and capture-root custody on a real controlled installation, and bind an authenticated versioned generation with writer-enforced expiration, supersession and revocation at reserve and retry. Only accepted non-Claude isolated carrier tuples may receive a grant. Keep the first-release catalog closed until independently signed target qualification, and preserve all existing gates and history.

Requires its own independently accepted Refine and JIT, signed hosted validation, independent source review, delivery and Close. Epic #2, C01 and production cutover are excluded.

[Accepted amendment](https://github.com/kburson/aitm/blob/planning/.aitm/stories/003/303/plan/2026-11-14-303-isolated-source-issuer-amendment.md) SHA-256 `cbfbf8a37edf0d4114380928d991a696629f9d5954f33374fd8c0e87ac87b377`.

Project 24 Rank 229.065.

## Independent Refine

Passed at 3.5 implementation hours with a single real macOS arm64 Grok pilot. The exact independent JIT binds the native witness and currentness contract. [Refine](plan/isolated-issuer-independent-refine-r1.md).

## Independent JIT

Two exact JIT reviews held. The recovery closed four findings and left admission provenance and reserve/retry coverage sign-off pending. The confirmation draft includes the retained admission predicate, source callers, and a four-case hosted proof. The accepted Project estimate is 3.5 hours and the draft proposes 3.8 hours. A further independent JIT review requires explicit authorization. [First review](plan/isolated-issuer-independent-jit-r1.md) · [Recovery](plan/isolated-issuer-independent-jit-r2.md) · [Confirmation draft](plan/2026-11-14-304-controlled-source-issuer-jit-r3.md).

## Independent JIT confirmation and Develop

The authorized confirmation passed at 3.8 implementation hours. The delivered #300 tree equals the separately reviewed candidate, including its existing first-read-only coverage recorder. Exercise single-candidate reserve unconditionally and prove the prior #300 recorder remains the only reachable decision-consuming path. [Exact JIT](plan/isolated-issuer-independent-jit-r3.md) · [Receipt](plan/isolated-issuer-jit-r3-receipt.json).

## Local Test and real pilot

The exact local candidate passed locked validation and the real isolated macOS Grok scope read and revocation test. [Local evidence](plan/isolated-issuer-local-test.json).

## Signed hosted Test

The candidate passed exact signed hosted Test and the unchanged policy. [Signed receipt](plan/isolated-issuer-signed-hosted-receipt.json) · [Policy replay](plan/isolated-issuer-hosted-policy-replay.json).

## Independent source hold and exact recovery

The first source review held. The recovery candidate binds the live pilot to its CI head and tree, documents the exact base and test inventory, and proves issuer activation, reachability and private refusal under the existing gates. [Hold](plan/isolated-issuer-independent-source-r1.md) · [Exact retest](plan/isolated-issuer-local-recovery.json).

## Signed recovery Test

The corrected candidate passed exact signed hosted Test and the unchanged policy. [Signed receipt](plan/isolated-issuer-signed-hosted-receipt-r2.json) · [Replay](plan/isolated-issuer-hosted-policy-replay-r2.json).

## Exact source confirmation

Independent source recovery held on the inventory, audit comparison and lexical handler evidence. The test-only correction passed exact local and signed hosted verification. A further source review awaits authorization. [Recovery](plan/isolated-issuer-independent-source-r2-receipt.json) · [Exact confirmation](plan/isolated-issuer-exact-confirmation.json).

## Owner-authorized source review

The unchanged source delta was refreshed onto current trunk. It passed locked local Test, signed hosted Test and the exact controlled Grok pilot. Independent source returned **PASS**. [Source receipt](plan/isolated-issuer-independent-source-r3-receipt.json) · [Signed Test](plan/isolated-issuer-signed-hosted-final.json).

## Close

PR #309 merged to trunk after signed hosted Test and independent source review. Native state is Closed Completed and the Project is Done. [Delivery](plan/isolated-issuer-verified-delivery.json) · [Native Close](plan/isolated-issuer-native-close.json).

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

