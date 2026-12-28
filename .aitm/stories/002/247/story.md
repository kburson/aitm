---
{
  "blocked-by": [
    2
  ],
  "blocking": [],
  "children": [
    248,
    249,
    250,
    251,
    252,
    253,
    254,
    255,
    256
  ],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/2026-11-11-1-hosted-dashboard-coverage-design.md",
    "attachments/2026-11-11-1-m6-read-only-preview-plan-review.md",
    "attachments/2026-11-11-1-m6-read-only-preview-plan.md",
    "attachments/2026-11-11-1-m6-read-only-preview-refinement.md",
    "attachments/2026-11-11-139-m6-timing-pilot-readback.json",
    "attachments/2026-11-11-139-m6-timing-pilot.md",
    "draft.md",
    "plan/2026-11-11-247-m6-viewer-decomposition.md",
    "plan/2026-12-13-local/README.md",
    "plan/2026-12-13-local/graph.json",
    "plan/2026-12-13-local/local-jit.md",
    "plan/2026-12-13-local/preview-jit.md",
    "plan/2026-12-13-local/reviews.md",
    "plan/backlog-hydration-receipt.json",
    "plan/reviews/2026-11-11-247-m6-decomposition-acceptance.md",
    "plan/reviews/2026-11-11-247-m6-decomposition-sar.md",
    "plan/reviews/2026-11-11-247-m6-decomposition-spr-round-1.md",
    "plan/reviews/2026-11-11-247-m6-decomposition-spr-round-2.md",
    "plan/reviews/2026-11-11-247-m6-xpr-full-read-audit.json",
    "plan/reviews/decomposition-patches/patch-001.diff",
    "plan/reviews/decomposition-patches/patch-002.diff",
    "plan/reviews/xpr-2026-11-11-m6/plan/2026-11-12-2026-11-11-247-m6-viewer-decomposition-review-794172cf9fbd41964f010085354f9df8/review-794172cf9fbd41964f010085354f9df8-author-response-1.md",
    "plan/reviews/xpr-2026-11-11-m6/plan/2026-11-12-2026-11-11-247-m6-viewer-decomposition-review-794172cf9fbd41964f010085354f9df8/review-794172cf9fbd41964f010085354f9df8-review-manifest.md",
    "plan/reviews/xpr-2026-11-11-m6/plan/2026-11-12-2026-11-11-247-m6-viewer-decomposition-review-794172cf9fbd41964f010085354f9df8/review-794172cf9fbd41964f010085354f9df8-reviewer-response-1.md",
    "plan/reviews/xpr-2026-11-11-m6/plan/2026-11-12-2026-11-11-247-m6-viewer-decomposition-review-794172cf9fbd41964f010085354f9df8/review-794172cf9fbd41964f010085354f9df8-reviewer-response-2.md",
    "retro/2026-12-13-delivery.md",
    "retro/2026-12-13-private/README.md",
    "retro/2026-12-13-private/reviews.md"
  ],
  "id": 247,
  "issue": "https://github.com/kburson/aitm/issues/247",
  "kind": "epic",
  "origin": ".aitm/drafts/2026-11/20261108-1310-viewer/draft.md",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Epic] M6 Viewer",
  "trips": []
}
---

# [Epic] M6 Viewer

[Issue](https://github.com/kburson/aitm/issues/247)

**Done** · [Private completion and Agent Cost](retro/2026-12-13-delivery.md). Earlier requirements below are historical where superseded by the local delivery scope.

[GitHub issue #247](https://github.com/kburson/aitm/issues/247) · [Product Epic #1](../../000/1/story.md)

Deliver the local viewer, then a static hosted viewer with progress, flow, timing and Cost, bumps, evidence summaries, retrospectives, and Discuss. Use the reviewed read-only preview to prove the pinned metrics and publication model.

[Graduated draft](draft.md) · [Accepted decomposition](plan/2026-11-11-247-m6-viewer-decomposition.md) · [#139 timing pilot](attachments/2026-11-11-139-m6-timing-pilot.md)

At decomposition all items were in Backlog. Each needs its own reviewed and accepted JIT implementation plan at pickup. Core Epic [#2](../../000/2/story.md) blocks #247. Formal M6 implementation follows the released M1 Core contracts tracked by [#72](../../000/72/story.md). See the plan for M2, timing, Cost and authorized hosting gates.

## Original backlog items

- [V01 #249 Build the pinned read-only preview data](../249/story.md)
- [V02 #248 Render and qualify the downloadable preview bundle](../248/story.md)
- [V03 #250 Consume released Core exports and serve the local viewer](../250/story.md)
- [V04 #251 Show story progress, hierarchy and detail](../251/story.md)
- [V05 #252 Show timing, Cost and evidence coverage in the local viewer](../252/story.md)
- [V06 #253 Show workflow flow history](../253/story.md)
- [V07 #254 Show evidence summaries, bumps and retrospectives](../254/story.md)
- [V08 #255 Add a read-only Discuss handoff](../255/story.md)
- [V09 #256 Qualify a static hosted build with synthetic data](../256/story.md)
- [V10 #258 Qualify real-data GitHub Pages hosting and issue links](../258/story.md)
- [V11 #257 Qualify timing replay and board-to-view parity](../257/story.md)
- [V12 #259 Qualify priced Cost replay and board-to-view parity](../259/story.md)
- [V13 #260 Qualify M6 release and publish the viewer tutorial](../260/story.md)

[Full decomposition review](plan/reviews/2026-11-11-247-m6-decomposition-acceptance.md) · [Backlog readback](plan/backlog-hydration-receipt.json)

## Cost integration dependency update

[The reviewed #230 replan](../230/plan/2026-11-11-230-cost-dependency-replan.md) resolves the prior #100 completion-accounting hold. #259 retains its qualified #230 and M2 gates. #260 retains #259 and its other accepted prerequisites.

## Dependency rank correction

Project #24 rank **270**. Historical status **Backlog**. See the [product dependency map](../../000/1/plan/2026-11-27-product-rank-scale.md) for the verified prerequisites.

## Owner-approved local scope

[Local runtime and CI](plan/2026-12-13-local/README.md) supersede the original public gates. [Deferred #1171](../../011/1171/story.md) owns V10–13. Public release stays optional and last.

## Private completion

[Linked PR #1172](https://github.com/kburson/aitm/pull/1172) · [Delivery, scope and Agent Cost](retro/2026-12-13-delivery.md). Completed on private Core #72. The approved local scope supersedes earlier hosting and release requirements. #1171 retains deferred work.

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

