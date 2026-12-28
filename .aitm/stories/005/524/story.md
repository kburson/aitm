---
{
  "blocked-by": [
    72
  ],
  "blocking": [
    1382
  ],
  "children": [
    525,
    1178,
    1179,
    1180,
    1181,
    1182,
    1183,
    1184,
    1185,
    1186,
    1187,
    1188,
    1189,
    1190
  ],
  "estimate": null,
  "expansions": [],
  "files": [
    "design/github-extension-design.md",
    "design/reviews/spec/2026-11-27-github-extension-design-review-a9af7c6091f4f1719529a371c02f6f77/review-a9af7c6091f4f1719529a371c02f6f77-author-response-1.md",
    "design/reviews/spec/2026-11-27-github-extension-design-review-a9af7c6091f4f1719529a371c02f6f77/review-a9af7c6091f4f1719529a371c02f6f77-author-response-2.md",
    "design/reviews/spec/2026-11-27-github-extension-design-review-a9af7c6091f4f1719529a371c02f6f77/review-a9af7c6091f4f1719529a371c02f6f77-review-manifest.md",
    "design/reviews/spec/2026-11-27-github-extension-design-review-a9af7c6091f4f1719529a371c02f6f77/review-a9af7c6091f4f1719529a371c02f6f77-reviewer-response-1.md",
    "design/reviews/spec/2026-11-27-github-extension-design-review-a9af7c6091f4f1719529a371c02f6f77/review-a9af7c6091f4f1719529a371c02f6f77-reviewer-response-2.md",
    "design/reviews/spec/2026-11-27-github-extension-design-review-a9af7c6091f4f1719529a371c02f6f77/review-a9af7c6091f4f1719529a371c02f6f77-reviewer-response-3.md",
    "draft.md",
    "plan/provider.md",
    "plan/reviews.md",
    "retro/2026-12-14-delivery.md",
    "retro/archive.json",
    "retro/checks.json",
    "retro/final-verifier.json",
    "retro/fixture/backlog-proof.json",
    "retro/fixture/delivery.json",
    "retro/fixture/fixture.yml",
    "retro/fixture/installed-1.json",
    "retro/fixture/installed-2.json",
    "retro/fixture/projection-proof.json",
    "retro/fixture/review.json",
    "retro/fixture/setup.json",
    "retro/post.json",
    "retro/qualification.md",
    "retro/reviews.md"
  ],
  "id": 524,
  "issue": "https://github.com/kburson/aitm/issues/524",
  "kind": "epic",
  "origin": ".aitm/drafts/2026-11/20261108-1310-github-extension/draft.md",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Epic] M2 GitHub provider and first hosted delivery",
  "trips": []
}
---

# [Epic] M2 GitHub provider and first hosted delivery

[Issue](https://github.com/kburson/aitm/issues/524)

**Done** · [Delivery evidence and Agent Cost](retro/2026-12-14-delivery.md). Earlier backlog status below is historical.

[#524](https://github.com/kburson/aitm/issues/524) · Parent [#1](https://github.com/kburson/aitm/issues/1) · Backlog

**Blocked by:** [#72](https://github.com/kburson/aitm/issues/72)

**Blocking:** None

Deliver aitm-github for the released Core. The scoped read-only adapter [#525](https://github.com/kburson/aitm/issues/525) can qualify ahead of M2’s remaining hosted work. M7 [#522](https://github.com/kburson/aitm/issues/522) uses that child’s handoff.

[Draft design](design/github-extension-design.md) · [Graduated draft](draft.md). The remaining M2 decomposition and epic estimate are refinement work.

## Reviewed sizing and delivery order

**Rank 260 · XL · 44.5 implementation agent-hours.** Aggregate provider work, including #525 once. Source access can land before the remaining M2 capabilities. [Claude Opus 5.5 XPR](design/reviews/spec/2026-11-27-github-extension-design-review-a9af7c6091f4f1719529a371c02f6f77/review-a9af7c6091f4f1719529a371c02f6f77-review-manifest.md).

## Accepted delivery amendment

[Reviewed scope and ordering](plan/provider.md) supersede the original forecast. The owner approved private disposable qualification and moved governed PR activation to #1176. #525 lands separately. H12 owns aggregate admission.

- #1178 · H4 · Bind the private host and Project configuration
- #1179 · H1 · Issue and reconcile a permanent backlog identity
- #1180 · H2 · Reconcile GitHub hierarchy and dependencies
- #1181 · H3 · Project published status with owner and version checks
- #1182 · H3b · Qualify staged timing and Cost projections
- #1183 · H5 · Verify default branch and protection capability
- #1184 · H6 · Bind draft provisioning and reconcile hosted identity
- #1185 · H7 · Verify hosted review and exact tested merge evidence
- #1186 · H8 · Translate scoped source and PR changes under broker fixtures
- #1187 · H9 · Verify ordered delivery and preserve the merge fence
- #1188 · H10 · Reconcile exact hosted retirement or hold
- #1189 · H11 · Qualify installed provider and live fixture parity
- #1190 · H12 · Retain hosted evidence and land the reviewed provider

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

