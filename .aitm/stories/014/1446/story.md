---
schema: "aitm.story/v0"
id: 1446
title: "[Defect] Detect a mismatched installed launcher before starting native work"
kind: "defect"
state: "review"
issue: "https://github.com/kburson/aitm/issues/1446"
parent: null
rank: 110
priority: "P0"
children: []
blocking: [1402]
blocked-by: []
created: "2026-12-25T03:12:49Z"
updated: "2026-12-25T05:11:54Z"
last-branch: "planning"
estimate: {"agent-hours": 2, "size": "S"}
origin: "https://github.com/kburson/aitm/issues/1402"
files: {"draft": null, "events": "events.jsonl", "design": ["design/launcher.md"], "plan": ["plan/launcher.md", "plan/direct-review.md", "plan/delivery-checklist.md"], "attachments": []}
expansions: []
trips: []
---

# [Defect] Detect a mismatched installed launcher before starting native work

Blocks #1402 · P0 · Rank 110 · S · Estimate 2 agent-hours

## Failure

The PATH build `0edce47af26f` and reviewed Core report the same version. Only the reviewed entry point accepts the draft issuer, plan-entry issuer and projection reader. A version check alone can select an unusable runtime.

## Smallest deliverable

For this adoption run, resolve the explicitly pinned isolated installation and verify its interpreter, package bytes, imports and required interfaces before any command with effects. Report the selected build and any mismatch. Verify the draft issuer, plan-entry issuer and projection reader parameters explicitly.

## Independent acceptance

Exercise two same-version builds. The stale build stops before any write. The approved build runs one disconnected read through the selected entry point. A changed payload fails. Preserve the selection receipt across a second invocation. Assert zero external sends.

Attach a failing baseline and passing replay with exact build, pinned inputs, observed effects and measured effort. Start with isolated tests. This defect alone cannot close #1402.

## Stop conditions

Stop before changing PATH or installing globally. Leave general release selection to #1260 and #1264. Selection alone grants no hosted authority. Stop at four agent-hours per defect including reviews. Report the failing boundary and seek owner direction before expanding scope.

## Review gates

- [x] Grok XPR accepted the exact story design.
- [x] Separate Grok XPR accepted the exact implementation plan before implementation.
- [x] Grok XPR accepted each PR at its current head before merge. Verify required CI and independent reviews. Renew review after changes.

Advisory consultations do not satisfy these gates. Owner authorized #1446 delivery using [formal direct sessions](plan/direct-review.md). See [delivery record](plan/delivery-checklist.md). No migration apply or cutover.

[Recovery milestones](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1402/plan/2026-12-25-recovery.md)

Linked PR [#1451](https://github.com/kburson/aitm/pull/1451) · [Sign-off](retro/close.md) · [Agent Cost](retro/cost.md)
