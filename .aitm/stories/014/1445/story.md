---
schema: "aitm.story/v0"
id: 1445
title: "[Defect] Import the ten blocked legacy story updates without losing evidence"
kind: "defect"
state: "review"
issue: "https://github.com/kburson/aitm/issues/1445"
parent: null
rank: 100
priority: "P0"
children: []
blocking: [1402]
blocked-by: []
created: "2026-12-25T03:12:39Z"
updated: "2026-12-25T04:39:30Z"
last-branch: "planning"
estimate: {"agent-hours": 3, "size": "M"}
origin: "https://github.com/kburson/aitm/issues/1402"
files: {"draft": null, "events": "events.jsonl", "design": ["design/updates.md"], "plan": ["plan/updates.md", "plan/direct-review.md", "plan/delivery-checklist.md"], "attachments": []}
expansions: []
trips: []
---

# [Defect] Import the ten blocked legacy story updates without losing evidence

Blocks #1402 · P0 · Rank 100 · M · Estimate 3 agent-hours

## Failure

The installed v0 dry run at planning `1ceffa1bd` rejects ten `core.story.updated` records on #1238, #1402, #1438–#1442. This prevents cutover prediction. Six are cleanup rank and estimate updates.

## Smallest deliverable

Given the ten pinned inputs, classify only reviewed payloads and provenance. Preserve raw bytes, order and provenance. Map each once during dry run without granting a lifecycle transition or issuing an identity.

## Independent acceptance

Exercise all ten, one malformed variant and an unknown required type. Both invalid cases must still block. Repeated mapping must agree. Compare the full dry run against the baseline. Clear exactly these ten blockers, retain the three #1158 opaque records and preserve all 52 issuance reservations. On the pinned input expect 9,798 mapped events and three opaque records. Zero remote effects.

Attach a failing baseline and passing replay with exact build, pinned inputs, observed effects and measured effort. Start with isolated tests. This defect alone cannot close #1402.

## Stop conditions

Stop on ambiguous meaning or any unrelated mapping change. No historical edits, blanket allowlist, declaration override or migration apply. Stop at four agent-hours per defect including reviews. Report the failing boundary and seek owner direction before expanding scope.

## Review gates

- [x] Grok XPR accepted the exact story design.
- [x] Separate Grok XPR accepted the exact implementation plan before implementation.
- [x] Grok XPR accepted each PR at its current head before merge. Verify required CI and independent reviews. Renew review after changes.

Advisory consultations do not satisfy these gates. Owner authorized #1445 delivery using [formal direct sessions](plan/direct-review.md). See [delivery record](plan/delivery-checklist.md). No migration apply or cutover.

[Recovery milestones](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1402/plan/2026-12-25-recovery.md)

Linked PR [#1450](https://github.com/kburson/aitm/pull/1450) · [Sign-off](retro/close.md) · [Agent Cost](retro/cost.md)
