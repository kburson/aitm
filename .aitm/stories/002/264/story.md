---
schema: "aitm.story/v0"
id: 264
title: "Add epic dependency maps for planning and the story viewer"
kind: "story"
state: "develop"
issue: "https://github.com/kburson/aitm/issues/264"
parent: null
children: [1228, 1229, 1230]
blocking: []
blocked-by: []
created: "2026-11-12T15:02:03Z"
updated: "2026-12-17T15:22:02.933Z"
last-branch: "planning"
estimate: {"agent-hours": null, "size": null}
priority: "P3"
origin: ".aitm/drafts/2026-11/20261112-0820-epic-dependency-maps/draft.md"
files: {"draft":"draft.md","events":"events.jsonl","design":["design/dependency-maps.md"],"plan":["plan/dependency-maps-implementation-plan.md"],"attachments":["attachments/pre-graduation-review/"]}
expansions: []
trips: []
---

# #264 Add epic dependency maps for planning and the story viewer

Linked follow-on to #247 outside the current M6 release. Design and Plan are accepted. The owner authorized private static work D1 through D4 on December 17. D5 onward remains deferred. The local planning command and viewer integration have separate pickup gates.

[GitHub issue #264](https://github.com/kburson/aitm/issues/264) · [M6 Viewer #247](../247/story.md) · [Design](design/dependency-maps.md) · [Implementation plan](plan/dependency-maps-implementation-plan.md) · [Pre-graduation review provenance](attachments/pre-graduation-review/design-reviews/README.md)

[Design acceptance](design/reviews/README.md) · [Plan acceptance](plan/reviews/README.md)

## Private static deliveries

#1228 sequential, #1229 isolated parallel with fixture handoff, #1230 shared batch of #1231 then #1232. Preliminary effort 13.75 agent-hours, counting the batch once. Parent remains open for viewer scope.

## Private static delivery · 2026-12-17

D1 through D4 reached trunk in [#1233](https://github.com/kburson/aitm/pull/1233), [#1234](https://github.com/kburson/aitm/pull/1234), [#1235](https://github.com/kburson/aitm/pull/1235) and [#1236](https://github.com/kburson/aitm/pull/1236). All five scoped issues are Done. [Observed qualification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1210/plan/live.md) covers the D1 follow-up, parallel D2 and shared D3–D4. Keep #264 open for D5 onward. No publication or attachment approval.
