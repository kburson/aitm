---
{
  "blocked-by": [
    182,
    329
  ],
  "blocking": [
    121
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/full-auto-marker-develop-1-335.json",
    "attachments/timing/full-auto-marker-planning-1-335.json",
    "attachments/timing/full-auto-marker-refine-1-335.json",
    "attachments/timing/full-auto-marker-source-confirmation-1-335.json",
    "attachments/timing/full-auto-marker-source-recovery-1-335.json",
    "attachments/timing/full-auto-marker-source-retained-custody-1-335.json",
    "plan/2026-11-15-335-grok-scope-marker-jit.md",
    "plan/2026-11-15-335-grok-scope-marker-refine.md",
    "plan/marker-corrected-inherited-controls.json",
    "plan/marker-corrected-local-test.json",
    "plan/marker-corrected-project-review.json",
    "plan/marker-corrected-project-test.json",
    "plan/marker-corrected-signed-hosted-test.json",
    "plan/marker-independent-jit-receipt.json",
    "plan/marker-independent-jit.md",
    "plan/marker-independent-refine-receipt.json",
    "plan/marker-independent-refine.md",
    "plan/marker-independent-source-r1-no-verdict.md",
    "plan/marker-independent-source-r1-receipt.json",
    "plan/marker-independent-source-r2-receipt.json",
    "plan/marker-independent-source-r2.md",
    "plan/marker-independent-source-r3-receipt.json",
    "plan/marker-independent-source-r3.md",
    "plan/marker-independent-source-r4-receipt.json",
    "plan/marker-independent-source-r4.md",
    "plan/marker-inherited-controls.json",
    "plan/marker-jit-pre-red-proofs.txt",
    "plan/marker-local-test.json",
    "plan/marker-native-close.json",
    "plan/marker-project-develop.json",
    "plan/marker-project-planning-actual.json",
    "plan/marker-project-planning.json",
    "plan/marker-project-refine.json",
    "plan/marker-project-review.json",
    "plan/marker-project-test.json",
    "plan/marker-retained-custody-inherited-controls.json",
    "plan/marker-retained-custody-local-test.json",
    "plan/marker-retained-custody-project-review.json",
    "plan/marker-retained-custody-project-test.json",
    "plan/marker-retained-custody-signed-hosted-test.json",
    "plan/marker-signed-hosted-test.json",
    "plan/marker-source-r2-inherited-controls.json",
    "plan/marker-source-r2-local-test.json",
    "plan/marker-source-r2-project-review.json",
    "plan/marker-source-r2-project-test.json",
    "plan/marker-source-r2-signed-hosted-test.json",
    "plan/marker-verified-delivery.json",
    "plan/reviews/archived-review-token-counts.json"
  ],
  "id": 335,
  "issue": "https://github.com/kburson/aitm/issues/335",
  "kind": "story",
  "origin": ".aitm/stories/001/121/plan/2026-11-15-121-grok-scope-marker-amendment.md",
  "parent": 100,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[M11f] Authenticate Grok scope marker receipts",
  "trips": []
}
---

# [M11f] Authenticate Grok scope marker receipts

[Issue](https://github.com/kburson/aitm/issues/335)

[Native issue](https://github.com/kburson/aitm/issues/335) · [Accepted parent plan](../../001/121/plan/2026-11-15-121-grok-scope-marker-amendment.md)

Rank 249.75, provisional Estimate 3.75 implementation hours. #182 and #329 are verified closed. Obtain independent Refine and JIT for the writer and verifier. #121 owns the coordinator consumer.

[Refinement proposal](plan/2026-11-15-335-grok-scope-marker-refine.md) enters independent review against the current native owner, publisher and verifier source.

[Exact JIT](plan/2026-11-15-335-grok-scope-marker-jit.md) is submitted for independent acceptance.

[Independent JIT](plan/marker-independent-jit.md) passed with eight binding conditions and four verified source checks for exact trunk. Develop uses the three accepted paths.

## Test

The exact candidate passed 1,502 locked local tests. The focused regressions cover one-use publication, exact native marked and project-only hookless paths, physical ancestry, stale and wrong authority, the read-only receipt callback and prefix substitution. [Exact local Test](plan/marker-local-test.json) · [PR #336](https://github.com/kburson/aitm/pull/336).

[Signed hosted Test](plan/marker-signed-hosted-test.json) verified the same exact candidate and inherited controls. Independent source review is submitted.

[First source attempt](plan/marker-independent-source-r1-receipt.json) returned no accepted verdict. The exact test and review packet are preserved for recovery.

## Source review recovery

The exact candidate passed 1,504 locked local tests. The regressions cover revocation after a native read, original owner custody, and the typed duplicate hook refusal. [Exact local Test](plan/marker-source-r2-local-test.json) · [PR #336](https://github.com/kburson/aitm/pull/336).

[Signed hosted Test](plan/marker-source-r2-signed-hosted-test.json) verified the same exact candidate and inherited controls. Independent source review is submitted.

[Independent source recovery verdict](plan/marker-independent-source-r2.md) returned **HOLD** on the exact signed candidate. [Receipt](plan/marker-independent-source-r2-receipt.json).

The corrected candidate passed 1,508 locked local tests. A signed replacement or revocation before bind leaves the original attempt unbound. A competing descriptor cannot acquire the publication lock through first scope application. [Exact local Test](plan/marker-corrected-local-test.json) · [PR #336](https://github.com/kburson/aitm/pull/336).

[Exact signed hosted Test](plan/marker-corrected-signed-hosted-test.json) passed with the inherited controls. The corrected source packet is ready. The ordinary source attempts were consumed and another paid review requires authorization. Packet SHA-256 `dd24d475b472589a6a4b20864dfbb5cc4f3b011d77023c51dbdc5eda192365e8`.

[Owner-authorized independent source verdict](plan/marker-independent-source-r3.md) returned **HOLD** on the exact signed candidate. [Receipt](plan/marker-independent-source-r3-receipt.json).

The corrected candidate passed 1,517 locked local tests. The signed-suite test paths now include a malformed, foreign and stopped process matrix and a signed profile rotation inside the receipt publication window. The product blobs match the previous independent review candidate. [Exact local Test](plan/marker-retained-custody-local-test.json) · [PR #336](https://github.com/kburson/aitm/pull/336).

[Exact signed hosted Test](plan/marker-retained-custody-signed-hosted-test.json) passed with the inherited controls. The signed suite now includes both custody proofs requested by independent source review. The prior authorized review held and another paid source review requires authorization. Packet SHA-256 `fea0aa3fd8b990791f97f6a4b5c9888de959a25e4e10410d0311bd6064caa3a4`.

[Owner-authorized independent source verdict](plan/marker-independent-source-r4.md) returned **PASS** on the exact signed candidate. [Receipt](plan/marker-independent-source-r4-receipt.json).

## Verified Close

[PR #336](https://github.com/kburson/aitm/pull/336) delivered the exact reviewed tree on trunk at 755fa2ece56cfa8c70a460b269d947ec6e958b2f. The native issue is Closed and Project 24 is Done. [Delivery proof](plan/marker-verified-delivery.json) · [Native Close proof](plan/marker-native-close.json).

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

