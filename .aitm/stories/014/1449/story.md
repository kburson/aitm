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
- [x] Grok XPR accepted each PR at its current head before merge. Verify required CI and independent reviews. Renew review after changes.

Advisory consultations do not satisfy these gates. Owner authorized #1449 delivery using [formal direct sessions](plan/direct-review.md). See [delivery record](plan/delivery-checklist.md). No migration apply or cutover.

[Recovery milestones](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1402/plan/2026-12-25-recovery.md)

## Delivery

Linked PR [#1454](https://github.com/kburson/aitm/pull/1454) merged as de361838e. [Signed delivery record](retro/close.md) · [Installed replay](plan/replay.md)

## Agent Cost

| Agent or sample | Duration ms | Cached input tokens | New input tokens | Output tokens | Provider USD | Billed USD |
|---|---:|---:|---:|---:|---:|---:|
| Codex author, SAR and closure | Unknown | Unknown | Unknown | Unknown | Unknown | Unknown |
| Grok 4.7 High design 01 XPR round 1 | 221214 | 8832 | 17369 | 18908 | 0.05188468 | Unknown |
| Grok 4.7 High design 01 XPR round 2 | 109299 | 8832 | 43618 | 9873 | 0.0513026 | Unknown |
| Grok 4.7 High plan 01 XPR round 1 | 231960 | 8832 | 18303 | 21923 | 0.0586704 | Unknown |
| Grok 4.7 High plan 02 XPR round 1 | 347154 | 8832 | 18622 | 31163 | 0.07773692 | Unknown |
| Grok 4.7 High plan 02 XPR round 2 | 61580 | 8832 | 58374 | 5534 | 0.05248512 | Unknown |
| Grok 4.7 High source 01 XPR round 1 | 336011 | 8832 | 27291 | 31859 | 0.08505168 | Unknown |
| Known subtotal | 1307218 | 52992 | 183577 | 119260 | 0.37713140 | Unknown |

Partial coverage. Provider-reported Grok usage separates input and cache reads. Reasoning is included in output. Durations are CLI reports and may overlap. No independent billing or complete Codex attribution.
