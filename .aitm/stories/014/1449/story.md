---
schema: "aitm.story/v0"
id: 1449
title: "[Defect] Recover one interrupted Project field repair without a duplicate write"
kind: "defect"
state: "review"
issue: "https://github.com/kburson/aitm/issues/1449"
parent: null
rank: 140
priority: "P0"
children: []
blocking: [1402]
blocked-by: []
created: "2026-12-25T03:12:51Z"
updated: "2026-12-25T08:35:45Z"
last-branch: "planning"
estimate: {"agent-hours": 4, "size": "M"}
origin: "https://github.com/kburson/aitm/issues/1402"
files: {"draft": null, "events": "events.jsonl", "design": ["design/repair.md"], "plan": ["plan/repair.md", "plan/direct-review.md", "plan/delivery-checklist.md"], "attachments": []}
expansions: []
trips: []
---

# [Defect] Recover one interrupted Project field repair without a duplicate write

Blocks #1402 · P0 · Rank 140 · M · Estimate 4 agent-hours

## Failure

The #1437 fixture began with matching fields. The live observer holds when repair is required. An interrupted repair has no demonstrated end-to-end recovery through that path.

## Smallest deliverable

For one synthetic Status mismatch under the bounded pilot single-writer rule, derive the intended value from published native evidence. Check the prior value, exact grant and other writers before a single claimed effect. Verify independently afterward and again after publication. Use #1437’s published child fixture with a deliberate prior Status mismatch and the same claim and observation conventions as issuance. Reuse the separate reader for verification. Receipt issuance remains outside this repair.

## Independent acceptance

In isolation, prove zero sends for an already correct value. Inject a lost response after one change, restart and reconcile without resending. Hold on drift, ambiguous readback or missing authority. Retain evidence for before, intended, observed and final state.

Attach a failing baseline and passing replay with exact build, pinned inputs, observed effects and measured effort. Start with isolated tests. This defect alone cannot close #1402.

## Stop conditions

Stop after one field. No generic setter, force overwrite, fabricated atomicity, other fields, closure or live operation. Preserve default refusal outside the approved case. Stop at four agent-hours per defect including reviews. Report the failing boundary and seek owner direction before expanding scope.

## Review gates

- [x] Grok XPR accepted the exact story design.
- [x] Separate Grok XPR accepted the exact implementation plan before implementation.
- [ ] Grok XPR accepted each PR at its current head before merge. Verify required CI and independent reviews. Renew review after changes.

Advisory consultations do not satisfy these gates. Owner authorized #1449 delivery using [formal direct sessions](plan/direct-review.md). See [delivery record](plan/delivery-checklist.md). No migration apply or cutover.

[Recovery milestones](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1402/plan/2026-12-25-recovery.md)
