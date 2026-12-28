---
{
  "blocked-by": [],
  "blocking": [
    105
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/github-binding-probe-attempt-1.md",
    "attachments/github-signing-probe-result.md",
    "attachments/local-delivery-checkpoint.md",
    "design/design.md",
    "design/github-tested-merge-binding-replan.md",
    "design/reviews/sar-2026-11-09-pr-attestation/review-manifest.md",
    "design/reviews/spr-2026-11-09-pr-attestation/review-manifest.md",
    "design/reviews/spr-2026-11-09-pr-attestation/reviewer-response-1.md",
    "design/reviews/spr-2026-11-09-pr-attestation/reviewer-response-2.md",
    "design/reviews/xpr-2026-11-09-pr-attestation/native/review-31cb99125142babd8d7777a8787e1d19-author-response-1.md",
    "design/reviews/xpr-2026-11-09-pr-attestation/native/review-31cb99125142babd8d7777a8787e1d19-review-manifest.md",
    "design/reviews/xpr-2026-11-09-pr-attestation/native/review-31cb99125142babd8d7777a8787e1d19-reviewer-response-1.md",
    "design/reviews/xpr-2026-11-09-pr-attestation/native/review-31cb99125142babd8d7777a8787e1d19-reviewer-response-2.md",
    "design/reviews/xpr-2026-11-09-pr-attestation/patch-000.diff",
    "design/reviews/xpr-2026-11-09-pr-attestation/patch-001.diff",
    "design/reviews/xpr-2026-11-09-pr-attestation/patch-002.diff",
    "design/reviews/xpr-2026-11-09-pr-attestation/retrieval-audit.md",
    "design/reviews/xpr-2026-11-09-pr-attestation/review-instructions.md",
    "design/reviews/xpr-2026-11-09-pr-attestation/review-manifest.md",
    "plan/delivery-checklist.md",
    "plan/delivery-jit-review.md",
    "plan/delivery-jit.md",
    "plan/hosted-shellcheck-fix-review.md",
    "plan/implementation-plan.md",
    "plan/jit.md",
    "plan/local-source-review.md",
    "plan/pickup-review.md",
    "plan/post-ci-source-review.md",
    "plan/signing-probe-jit.md",
    "plan/signing-probe-pickup-review.md",
    "retro/2026-11-10-ci-bootstrap.md"
  ],
  "id": 104,
  "issue": "https://github.com/kburson/aitm/issues/104",
  "kind": "story",
  "origin": ".aitm/stories/001/103/plan/implementation-plan.md",
  "parent": 103,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[CI1] Bootstrap Actions and Python validation",
  "trips": []
}
---

# [CI1] Bootstrap Actions and Python validation

[Issue](https://github.com/kburson/aitm/issues/104)

[GitHub issue #104](https://github.com/kburson/aitm/issues/104) · [Parent #103](../103/story.md) · [Parent plan](../103/plan/implementation-plan.md).

Deliver the first real Actions route with the full supported macOS suite, 90% product and helper line coverage, exact wheel smoke, and stable aggregate. Use manual exact evidence for this leaf. Verify protected delivery, the trunk check and the representative integration-target route before its own sign-off.

Refined forecast **4.0 implementation agent-hours**. Leaf design, implementation plan and exact JIT accepted in [pickup review](plan/pickup-review.md). Attempt 1 returned to **Planning** after the hosted job succeeded and the binding gate failed. [Exact binding probe evidence](attachments/github-binding-probe-attempt-1.md). [Delivery checklist](plan/delivery-checklist.md).

[Ordinary PR binding design and replan](design/github-tested-merge-binding-replan.md) accepted on exact SHA-256 `c5771f307d55aafe79d8dcb6fed4940f5d1dbdda2ee9e2eb616f208215abedf0` through [SAR](design/reviews/sar-2026-11-09-pr-attestation/review-manifest.md), [independent manual Codex SPR](design/reviews/spr-2026-11-09-pr-attestation/review-manifest.md), [native Claude XPR](design/reviews/xpr-2026-11-09-pr-attestation/review-manifest.md). It adds a signed attempt-to-merge proof while preserving the normal story PR. #104 remains in Planning. The previous JIT is historical. A refreshed JIT, separate execution and publication authorization, and successful live proof are required before production CI work.

A [fresh JIT](plan/signing-probe-jit.md) and [independent control review](plan/signing-probe-pickup-review.md) authorize one ordinary PR signing probe. The owner authorized the scoped signing permissions and public attestation for this probe. #104 remains in Planning.

The [single authorized signing probe](attachments/github-signing-probe-result.md) passed on draft PR #107. The certificate and signed evidence bind the exact run attempt to GitHub’s temporary merge. This checkpoint leaves #104 in Planning and records no production gate.

The [delivery JIT](plan/delivery-jit.md) and [scoped review](plan/delivery-jit-review.md) admit local preparation and review under Full-Auto. The production signing-capable push and pre-Develop transition are held pending the applicable separate authority.

[Local delivery checkpoint](attachments/local-delivery-checkpoint.md) records exact independently reviewed source and passing local evidence. The recurring-signing authorization and first-production-gate preflight remain open.

Full-Auto delivery resumed on November 10. The owner authorized recurring public attestations with the reviewed permissions and sanitized digests and metadata, and authorized #104 to enter Develop before the first CI result. Actual passing CI and independent review remain merge gates.

Delivered through [PR #107](https://github.com/kburson/aitm/pull/107). The trunk and integration proof passed and the issue is closed. The [implementing agent retrospective](retro/2026-11-10-ci-bootstrap.md) records the final evidence. [Proof PR #108](https://github.com/kburson/aitm/pull/108) remains unmerged for #105.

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
    "label": "Ready for Plan",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "ready-for-plan",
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

