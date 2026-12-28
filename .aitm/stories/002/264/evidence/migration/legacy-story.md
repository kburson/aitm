---
schema: "aitm.story/v0"
id: 264
title: "Add epic dependency maps for planning and the story viewer"
kind: "epic"
state: "done"
issue: "https://github.com/kburson/aitm/issues/264"
parent: null
children: [1228, 1229, 1230]
blocking: []
blocked-by: []
created: "2026-11-12T15:02:03Z"
updated: "2026-12-17T22:38:28.636Z"
last-branch: "planning"
estimate: {"agent-hours": 13.75, "size": "Epic", "scope": "static D1-D4, shared batch once"}
priority: "P3"
origin: ".aitm/drafts/2026-11/20261112-0820-epic-dependency-maps/draft.md"
files: {"draft":"draft.md","events":"events.jsonl","design":["design/dependency-maps.md"],"plan":["plan/dependency-maps-implementation-plan.md"],"attachments":["attachments/pre-graduation-review/"]}
expansions: []
trips: []
---

# #264 Add epic dependency maps for planning and the story viewer

## Scope decision and signoff · 2026-12-17

The owner approved closing #264 for the private D1–D4 static tool. [Viewer pickup findings](https://github.com/kburson/aitm/blob/planning/.aitm/stories/002/264/plan/viewer-pickup.md) document the contract gap. #1239 owns the Core export, #1240 owns local D5–D7 after #1239, and #1241 owns hosted D8 under #1171 after #1240 and #258. The accepted design and plan remain intact. No hosting, publication or attachment was authorized.

The coordinator signs off on the static CLI, Mermaid, SVG and audit. Verified #1228 via #1233 and #1234, #1229 via #1235, and #1230 with #1231 and #1232 via #1236. All four PRs merged into trunk. All five descendants are Done. The explicit replay passed 168 tests and 121 subtests, including both historical #133 pins. Estimate 13.75 implementation agent-hours counts the shared batch once.

## Retrospective

The private tool produced matching maps and audit data. Verify actual renderer execution in hosted logs and retain a separate historical replay. Check native PR fields and coverage at closure. Validate the viewer export before scheduling integration. Project 24 has no configured Disposition options. Delivery is recorded here as completed for the static scope. Billed Cost is unknown.

## Agent Cost

Observed subtotals include the earlier D1 attempts with incomplete attribution. They exclude unobserved coordination, independent observation and later administrative work. The D3–D4 shared batch appears once. Cache writes are supplemental. No invoice is available.

| Scope | Observed agent ms | Cached input | New input | Output | Billed |
|---|---:|---:|---:|---:|---|
| #1228 | 1469977 | 23954999 | 253393 | 73756 | Unknown |
| #1229 | 821246 | 7311335 | 151145 | 51456 | Unknown |
| #1230 | 1254892 | 16415792 | 331703 | 79601 | Unknown |

[Original design](design/dependency-maps.md) · [Accepted plan](plan/dependency-maps-implementation-plan.md) · [Delivery checklist](plan/delivery-checklist.md)

## Original scope and static checkpoint (superseded by the split)

Linked follow-on to #247 outside the current M6 release. Design and Plan are accepted. The owner authorized private static work D1 through D4 on December 17. D5 onward remains deferred. The local planning command and viewer integration have separate pickup gates.

[GitHub issue #264](https://github.com/kburson/aitm/issues/264) · [M6 Viewer #247](../247/story.md) · [Design](design/dependency-maps.md) · [Implementation plan](plan/dependency-maps-implementation-plan.md) · [Pre-graduation review provenance](attachments/pre-graduation-review/design-reviews/README.md)

[Design acceptance](design/reviews/README.md) · [Plan acceptance](plan/reviews/README.md)

## Private static deliveries

#1228 sequential, #1229 isolated parallel with fixture handoff, #1230 shared batch of #1231 then #1232. Preliminary effort 13.75 agent-hours, counting the batch once. Viewer scope subsequently transferred.

## Private static delivery · 2026-12-17

D1 through D4 reached trunk in [#1233](https://github.com/kburson/aitm/pull/1233), [#1234](https://github.com/kburson/aitm/pull/1234), [#1235](https://github.com/kburson/aitm/pull/1235) and [#1236](https://github.com/kburson/aitm/pull/1236). All five scoped issues are Done. [Observed qualification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1210/plan/live.md) covers the D1 follow-up, parallel D2 and shared D3–D4. D5 onward transferred to #1239–#1241. No publication or attachment approval.

## Project 24 delivery review

**Actual 7.2778 h** · Partial · Status reconstruction · delivery review only.

Calculation `round(26200 seconds / 3600, 4) = 7.2778 h`. Project 24 Planning at 2026-12-17T15:20:49Z through GitHub closure at 2026-12-17T22:37:29Z. Includes CI, review, pauses and time awaiting closure. Individual owner-only waits could not be isolated. Use only for delivery review. Continuous enrollment and a separate acknowledged endpoint are required for verified delivery. Exclude from estimator training. Includes time between the static delivery and scope decision. The epic has no single enrolled end-to-end receipt. Parallel children count once.
