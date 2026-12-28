---
{
  "blocked-by": [
    142
  ],
  "blocking": [
    172,
    267,
    286
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/133-native-progress-20261116-143.json",
    "design/2026-11-12-143-local-tia-design.md",
    "design/reviews/sar-2026-11-12-wave50-design/143-design-review-r1.md",
    "design/reviews/sar-2026-11-12-wave50-design/review-manifest.md",
    "plan/143-focused-nodeids.txt",
    "plan/143-local-validation-717da4ce2540.md",
    "plan/143-local-validation-e2c87eef770b.md",
    "plan/143-replacement-focused-nodeids.txt",
    "plan/2026-11-12-143-jit.md",
    "plan/2026-11-12-143-local-tia.md",
    "plan/2026-11-12-143-refinement.md",
    "plan/closure-receipt.json",
    "plan/delivery-checklist.md",
    "plan/hosted-attempt-1-717da4ce2540.json",
    "plan/native-advisory-717da4ce2540.json",
    "plan/native-run-r1-diagnostic.md",
    "plan/owner-disposition-717da4ce2540.json",
    "plan/premerge-rules-717da4ce2540.json",
    "plan/premerge-verifier-717da4ce2540.json",
    "plan/review-entry-signature-717da4ce2540.json",
    "plan/reviews/143-formal-sar-r1.md",
    "plan/reviews/sar-2026-11-12-wave50-jit/143-plan-jit-review-r1.md",
    "plan/reviews/sar-2026-11-12-wave50-jit/review-manifest.md",
    "plan/verified-delivery-717da4ce2540.json",
    "plan/verifier-pass-717da4ce2540.json",
    "retro/2026-11-12-143-implementer-retrospective.md"
  ],
  "id": 143,
  "issue": "https://github.com/kburson/aitm/issues/143",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133 T06] Deliver local advisory feedback",
  "trips": []
}
---

# [#133 T06] Deliver local advisory feedback

[Issue](https://github.com/kburson/aitm/issues/143)

[GitHub issue #143](https://github.com/kburson/aitm/issues/143) · [Parent #133](../133/story.md) · [Exact accepted plan section](https://github.com/kburson/aitm/blob/dbe0d68b3e7b977c9fbf51e26d9ae8c6f629af84/.aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md#L256)

**Required predecessors** [T05 #142](../142/story.md).

The planning estimate is 3 implementation agent-hours.
Recheck it at the leaf's own refinement and JIT. The parent plan
defines this leaf's boundaries. Its own applicable design, plan, JIT,
dependency proof, and implementation authority govern pickup.

## Accepted plan excerpt

### T06. Deliver local advisory feedback — 3h, P2, T05

**Owns** `tools/ci/tia/local.py`, `test_tia_local.py`.
**Interface** `python -m tools.ci.tia.local --base <ref> --plan|--run`.

- [ ] `test_local_dirty_snapshot_never_mints_hosted_proof` and
  `test_selection_failure_runs_entire_applicable_suite` check output
  scope, deduped IDs, actual exit status and full escalation.
- [ ] Render summary plus a machine-readable plan and runner result.
  Stop on post-snapshot drift or unsupported required capability.
  V(local) passes and a controlled local fixture runs both modes.

## Wave 50 leaf design and refinement

- [Design](design/2026-11-12-143-local-tia-design.md) · SHA-256 `467f647b560118c51783313118b01854c8cecb4fc4d53083005a00411cdcbc96`
- [Refinement](plan/2026-11-12-143-refinement.md) · SHA-256 `8320cbccf6f113b8001d900f020fec8a79a61ff1c7b2bcd6195ffa0b16019e99`
- [Independent review](design/reviews/sar-2026-11-12-wave50-design/review-manifest.md)

## Wave 50 Plan and JIT

- [Plan](plan/2026-11-12-143-local-tia.md) · SHA-256 `5da21fa6b30418d58dd1d5cbf18f6b9b022552ed2d5f0b3c05e3331c6b027b63`
- [Jit](plan/2026-11-12-143-jit.md) · SHA-256 `febd54ed163210198097dd69c825644b489a68e09fbbb3213cfbcadf800316ab`
- [Independent review](plan/reviews/sar-2026-11-12-wave50-jit/review-manifest.md)

## Wave 50 candidate validation

[Source PR](https://github.com/kburson/aitm/pull/265) · [Local validation](plan/143-local-validation-e2c87eef770b.md) · [Delivery checklist](plan/delivery-checklist.md).

Attempt 1 head `e2c87eef770bd89a2ab68c7795a7d0a34398cfef`, branch tree `8b71d7263241fdeb8f4e057f4daa6b5b14d0ac82`, target base `0dfbcf0c4b346fe014674aae0775a82f40e3a9b8`. Hosted exact-candidate verification and independent review are pending.

## Wave 50 replacement candidate validation

[Source PR](https://github.com/kburson/aitm/pull/265) · [Local validation](plan/143-local-validation-717da4ce2540.md) · [Delivery checklist](plan/delivery-checklist.md).

Attempt 1 head `717da4ce2540d4ba52f340cd3fe276fc43ccfb5b`, branch tree `2f5169c7e1129f0cdb089b9d52ffe776de6af782`, target base `0dfbcf0c4b346fe014674aae0775a82f40e3a9b8`. Hosted exact-candidate verification and independent review are pending.

### Evidence-based owner disposition

The Wave 50 coordinator applied the owner’s standing delegation to the exact candidate and verified all required evidence. [Disposition](plan/owner-disposition-717da4ce2540.json) · [Trusted verifier](plan/verifier-pass-717da4ce2540.json) · [Authenticated readback](plan/review-entry-signature-717da4ce2540.json). Independent SAR on this exact candidate follows Review admission.

### Independent PR review

[Formal SAR verdict](plan/reviews/143-formal-sar-r1.md) records **accepted** for head `717da4ce2540d4ba52f340cd3fe276fc43ccfb5b` and tested tree `2f5169c7e1129f0cdb089b9d52ffe776de6af782`.

### Verified trunk delivery

[Delivery receipt](plan/verified-delivery-717da4ce2540.json) confirms merge `22f265b6aa7c24050c2d798d7e16c1796701cf64`, its exact ordered parents and reviewed tree `2f5169c7e1129f0cdb089b9d52ffe776de6af782` on protected `trunk`. Implementer sign-off and closure follow.

### Implementer sign-off

[Signed retrospective](retro/2026-11-12-143-implementer-retrospective.md) covers the verified source and delivery.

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

