---
{
  "blocked-by": [
    139,
    140
  ],
  "blocking": [
    149,
    292
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/133-native-progress-20261116-147.json",
    "design/2026-11-11-147-bind-gate-changes-design.md",
    "design/reviews/spr-2026-11-11-wave30-design/2026-11-11-147-design-author-response-r1.md",
    "design/reviews/spr-2026-11-11-wave30-design/2026-11-11-147-design-refinement-review-r1.md",
    "design/reviews/spr-2026-11-11-wave30-design/2026-11-11-147-design-refinement-review-r2.md",
    "design/reviews/spr-2026-11-11-wave30-design/design-revision.diff",
    "design/reviews/spr-2026-11-11-wave30-design/refinement-revision.diff",
    "design/reviews/spr-2026-11-11-wave30-design/review-manifest.md",
    "plan/2026-11-11-147-bind-gate-changes.md",
    "plan/2026-11-11-147-jit.md",
    "plan/2026-11-11-147-refinement-draft.md",
    "plan/2026-11-11-147-refinement.md",
    "plan/base-refresh-15b3076.md",
    "plan/closure-receipt.json",
    "plan/delivery-checklist-r2.md",
    "plan/delivery-checklist-r3.md",
    "plan/delivery-checklist.md",
    "plan/hosted-readback-0d8f8ea353d7.json",
    "plan/hosted-readback-a9f97f937369.json",
    "plan/hosted-signature-0d8f8ea353d7.json",
    "plan/hosted-signature-a9f97f937369.json",
    "plan/local-focused-nodeids-r2.txt",
    "plan/local-focused-nodeids-r3.txt",
    "plan/local-focused-nodeids.txt",
    "plan/local-validation-r2.md",
    "plan/local-validation-r3.md",
    "plan/local-validation.md",
    "plan/owner-disposition-0d8f8ea353d7.json",
    "plan/owner-disposition-26e8ba1aa41e.json",
    "plan/premerge-rules-26e8ba1aa41e.json",
    "plan/premerge-verifier-26e8ba1aa41e.json",
    "plan/review-entry-signature-0d8f8ea353d7.json",
    "plan/review-entry-signature-26e8ba1aa41e.json",
    "plan/reviews/147-formal-sar-r1.md",
    "plan/reviews/147-formal-sar-r2.md",
    "plan/reviews/2026-11-11-147-source-owner-assessment-r2.md",
    "plan/reviews/2026-11-11-147-source-owner-assessment.md",
    "plan/reviews/spr-2026-11-11-wave30-jit/2026-11-11-147-plan-jit-review.md",
    "plan/reviews/spr-2026-11-11-wave30-jit/review-manifest.md",
    "plan/verified-delivery-26e8ba1aa41e.json",
    "plan/verifier-hold-0d8f8ea353d7.json",
    "plan/verifier-hold-a9f97f937369.json",
    "plan/verifier-pass-0d8f8ea353d7.json",
    "plan/verifier-pass-26e8ba1aa41e.json",
    "retro/2026-11-11-147-implementer-retrospective.md"
  ],
  "id": 147,
  "issue": "https://github.com/kburson/aitm/issues/147",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133 T10] Bind gate changes and inventory dispositions",
  "trips": []
}
---

# [#133 T10] Bind gate changes and inventory dispositions

[Issue](https://github.com/kburson/aitm/issues/147)

[GitHub issue #147](https://github.com/kburson/aitm/issues/147) · [Parent #133](../133/story.md) · [Exact accepted plan section](https://github.com/kburson/aitm/blob/dbe0d68b3e7b977c9fbf51e26d9ae8c6f629af84/.aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md#L320)

**Required predecessors** [T02 #139](../139/story.md), [T03 #140](../140/story.md).

The planning estimate is 3.5 implementation agent-hours.
Recheck it at the leaf's own refinement and JIT. The parent plan
defines this leaf's boundaries. Its own applicable design, plan, JIT,
dependency proof, and implementation authority govern pickup.

## Accepted plan excerpt

### T10. Bind gate changes and inventory dispositions — 3.5h, P1, T02/T03

**Owns** `tools/ci/tia/controls.py`, `test_tia_controls.py`.
**Interface** `qualify_controls(base, candidate, approvals) -> ControlDisposition`
and `applicable_inventory(reference, target, dispositions) -> Inventory`.

- [ ] `test_control_edit_requires_full_and_independent_disposition`
  holds a gate-defining diff until the trusted approval binds exact
  source, control and scope. A candidate cannot amend its own rules.
- [ ] `test_reference_inventory_requires_intervening_dispositions`
  compares current exact scope to an older qualified reference
  only through verified ordered dispositions. Reject stale, missing
  or wrong-scope approval. V(controls) passes. T12/T14/T15/T24/T34
  consume these same rules for ordinary, scheduled, repair and selected
  paths, without inventing a new approval source.

## Wave 3 refinement draft

Rank 30. The required predecessors are Closed as completed and marked Done. [Refinement draft](plan/2026-11-11-147-refinement-draft.md).

## Wave 30 leaf design and refinement

- [Design](design/2026-11-11-147-bind-gate-changes-design.md) · SHA-256 `b4df3f9233e71f90627fee92f4031664122560739a63c2810310863611660746`
- [Refinement](plan/2026-11-11-147-refinement.md) · SHA-256 `db9524f3e5b595c4e4bfee2d537728eca3831c341cd1f43f4f2bf41dea08aeba`
- [Independent review](design/reviews/spr-2026-11-11-wave30-design/review-manifest.md)

## Wave 30 Plan and JIT

- [Plan](plan/2026-11-11-147-bind-gate-changes.md) · SHA-256 `08d5840595fa108bae1929e7d36ca3cba1425b507432652bfad36eb1d7917af9`
- [Jit](plan/2026-11-11-147-jit.md) · SHA-256 `f70f836effa5e66c30acc0be0f53ca38a19501a62511055748f47d7b389300c2`
- [Independent review](plan/reviews/spr-2026-11-11-wave30-jit/review-manifest.md)

## Wave 30 candidate validation

[Source PR](https://github.com/kburson/aitm/pull/261) · [Local validation](plan/local-validation.md) · [Delivery checklist](plan/delivery-checklist.md).

Attempt 1 head `a9f97f937369192b6f565f6d5cec1e26340358ab`, branch tree `b3aef9e5f6b75aa987f443bc6133d5a243147011`, target base `71aa5c880fc6a1db1cf676dfc663373f02ef7b16`. Hosted exact-candidate verification and independent review are pending.

### First candidate and rework

The first candidate completed six hosted jobs with authenticated signature custody. Its independent source assessment required correction, so the story returned to Develop within the same attempt. [Hosted readback](plan/hosted-readback-a9f97f937369.json) · [Signature](plan/hosted-signature-a9f97f937369.json) · [Source assessment](plan/reviews/2026-11-11-147-source-owner-assessment.md).

## Wave 30 replacement candidate validation

[Source PR](https://github.com/kburson/aitm/pull/261) · [Local validation](plan/local-validation-r2.md) · [Delivery checklist](plan/delivery-checklist.md).

Attempt 1 head `0d8f8ea353d71ab19802e882ceecbd105e6837ae`, branch tree `9699130f9be8411cb2a5646197e803956b1ef1b3`, target base `71aa5c880fc6a1db1cf676dfc663373f02ef7b16`. Hosted exact-candidate verification and independent review are pending.

### Hosted validation and delivery hold

[Exact hosted run](https://github.com/kburson/aitm/actions/runs/43142104151/attempts/1) completed with `success`. [Independent source assessment](plan/reviews/2026-11-11-147-source-owner-assessment-r2.md). The [trusted verifier](plan/verifier-hold-0d8f8ea353d7.json) requires the owner's disposition for tree `9699130f9be8411cb2a5646197e803956b1ef1b3`. Formal review and merge readiness remain pending.

### Evidence-based owner disposition

The Wave 30 coordinator applied the owner’s standing delegation to the exact candidate and verified all required evidence. [Disposition](plan/owner-disposition-0d8f8ea353d7.json) · [Trusted verifier](plan/verifier-pass-0d8f8ea353d7.json) · [Authenticated readback](plan/review-entry-signature-0d8f8ea353d7.json). Independent SAR on this exact candidate follows Review admission.

### Independent PR review

[Formal SAR verdict](plan/reviews/147-formal-sar-r1.md) records **changes-requested** for head `0d8f8ea353d71ab19802e882ceecbd105e6837ae` and tested tree `9699130f9be8411cb2a5646197e803956b1ef1b3`.

## Wave 30 replacement candidate validation

[Source PR](https://github.com/kburson/aitm/pull/261) · [Local validation](plan/base-refresh-15b3076.md) · [Delivery checklist](plan/delivery-checklist.md).

Attempt 1 head `26e8ba1aa41eb8eb1c26d963a189c5cc43771a85`, branch tree `cab945d1c8bdd14bab3b1f7aa06fde7b023f9357`, target base `15b3076848e726c3fed62c2725621106a04246ef`. Hosted exact-candidate verification and independent review are pending.

### Evidence-based owner disposition

The Wave 30 coordinator applied the owner’s standing delegation to the exact candidate and verified all required evidence. [Disposition](plan/owner-disposition-26e8ba1aa41e.json) · [Trusted verifier](plan/verifier-pass-26e8ba1aa41e.json) · [Authenticated readback](plan/review-entry-signature-26e8ba1aa41e.json). Independent SAR on this exact candidate follows Review admission.

### Independent PR review

[Formal SAR verdict](plan/reviews/147-formal-sar-r2.md) records **accepted** for head `26e8ba1aa41eb8eb1c26d963a189c5cc43771a85` and tested tree `cab945d1c8bdd14bab3b1f7aa06fde7b023f9357`.

### Verified trunk delivery

[Delivery receipt](plan/verified-delivery-26e8ba1aa41e.json) confirms merge `011342493399ed6e8a12ba0e9c2a4a1e9efaf294`, its exact ordered parents and reviewed tree `cab945d1c8bdd14bab3b1f7aa06fde7b023f9357` on protected `trunk`. Implementer sign-off and closure follow.

### Implementer sign-off

[Signed retrospective](retro/2026-11-11-147-implementer-retrospective.md) covers the verified source and delivery.

### Closure

[Closure receipt](plan/closure-receipt.json) records the issue Closed as completed, Project Done and the remaining native dependency links.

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

