---
{
  "blocked-by": [
    72,
    525
  ],
  "blocking": [
    523
  ],
  "children": [
    1192,
    1193,
    1194,
    1195,
    1196,
    1197
  ],
  "estimate": null,
  "expansions": [],
  "files": [
    "design/history-import-design.md",
    "design/reviews/spec/2026-11-27-history-import-design-review-da800297e0b0c147b91cbdf5f1aad338/review-da800297e0b0c147b91cbdf5f1aad338-author-response-1.md",
    "design/reviews/spec/2026-11-27-history-import-design-review-da800297e0b0c147b91cbdf5f1aad338/review-da800297e0b0c147b91cbdf5f1aad338-review-manifest.md",
    "design/reviews/spec/2026-11-27-history-import-design-review-da800297e0b0c147b91cbdf5f1aad338/review-da800297e0b0c147b91cbdf5f1aad338-reviewer-response-1.md",
    "design/reviews/spec/2026-11-27-history-import-design-review-da800297e0b0c147b91cbdf5f1aad338/review-da800297e0b0c147b91cbdf5f1aad338-reviewer-response-2.md",
    "draft.md",
    "plan/history.md",
    "plan/reviews.md",
    "retro/2026-12-15-delivery.md",
    "retro/checks.json",
    "retro/final-verifier.json",
    "retro/post.json",
    "retro/qualification.md",
    "retro/reviews.md",
    "retro/validation.json"
  ],
  "id": 522,
  "issue": "https://github.com/kburson/aitm/issues/522",
  "kind": "epic",
  "origin": ".aitm/drafts/2026-11/20261108-1310-history-import/draft.md",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Epic] M7 History import and validated corpus",
  "trips": []
}
---

# [Epic] M7 History import and validated corpus

[Issue](https://github.com/kburson/aitm/issues/522)

**Done** · [Delivery evidence and Agent Cost](retro/2026-12-15-delivery.md). Earlier backlog status below is historical.

[#522](https://github.com/kburson/aitm/issues/522) · Parent [#1](../../000/1/story.md) · Backlog

## Scope

Import and validate the legacy history corpus using a released Core data and reader contract. Hand off the sealed corpus to [#523](https://github.com/kburson/aitm/issues/523). The rubric is a consumer of the export.

## Prerequisites

Native blockers: [#72](https://github.com/kburson/aitm/issues/72), [#525](https://github.com/kburson/aitm/issues/525).

Source access is gated on the qualified read-only adapter and handoff receipt from [#525](https://github.com/kburson/aitm/issues/525), under M2 [#524](https://github.com/kburson/aitm/issues/524). M7 may start once its own prerequisites are satisfied.

## Design

[Draft design](design/history-import-design.md) · [Graduated draft](draft.md) · [Native readback](../../000/1/plan/2026-11-26-m7-m8-graduation.json). Size, estimate, and bounded child decomposition remain for refinement.

## Reviewed sizing and delivery order

**Rank 290 · Feature · 18.5 implementation agent-hours.** Validated legacy corpus and handoff to #523. The provider adapter and rubric work have their own estimates. [Claude Opus 5.5 XPR](design/reviews/spec/2026-11-27-history-import-design-review-da800297e0b0c147b91cbdf5f1aad338/review-da800297e0b0c147b91cbdf5f1aad338-review-manifest.md).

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

