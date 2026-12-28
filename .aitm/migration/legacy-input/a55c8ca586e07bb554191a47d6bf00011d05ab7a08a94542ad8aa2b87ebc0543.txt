---
schema: "aitm.story/v0"
id: 524
title: "[Epic] M2 GitHub provider and first hosted delivery"
kind: "epic"
state: done
linked-pr: "https://github.com/kburson/aitm/pull/1191"
issue: "https://github.com/kburson/aitm/issues/524"
parent: 1
children: [525, 1178, 1179, 1180, 1181, 1182, 1183, 1184, 1185, 1186, 1187, 1188, 1189, 1190]
blocking: [1382]
blocked-by: [72]
created: "2026-11-27T06:05:33Z"
updated: "2026-12-25T18:49:52Z"
last-branch: "planning"
estimate: {"agent-hours":50.75,"size":"XL","scope":"reviewed provider decomposition"}
priority: "P1"
origin: ".aitm/drafts/2026-11/20261108-1310-github-extension"
files: {"draft":"draft.md","events":"events.jsonl","design":["design/github-extension-design.md"],"plan":["plan/provider.md","plan/reviews.md"],"attachments":[]}
expansions: []
trips: []
rank: 270
---

# [Epic] M2 GitHub provider and first hosted delivery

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
