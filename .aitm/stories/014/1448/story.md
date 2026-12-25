---
schema: "aitm.story/v0"
id: 1448
title: "[Defect] Verify Backlog acknowledgement through a separate Project reader"
kind: "defect"
state: "review"
issue: "https://github.com/kburson/aitm/issues/1448"
parent: null
rank: 130
priority: "P0"
children: []
blocking: [1402]
blocked-by: []
created: "2026-12-25T03:12:50Z"
updated: "2026-12-25T07:51:55Z"
last-branch: "planning"
estimate: {"agent-hours": 3, "size": "M"}
origin: "https://github.com/kburson/aitm/issues/1402"
files: {"draft": null, "events": "events.jsonl", "design": ["design/reader.md"], "plan": ["plan/reader.md", "plan/direct-review.md", "plan/delivery-checklist.md"], "attachments": []}
expansions: []
trips: []
---

# [Defect] Verify Backlog acknowledgement through a separate Project reader

Blocks #1402 · P0 · Rank 130 · M · Estimate 3 agent-hours

## Failure

The bot read empty public Project metadata through REST. That does not authenticate a populated issue, item, field value or the writer’s receipt. The prior continuous replay supplied synthetic authority.

## Smallest deliverable

Use the existing projection reader contract to check one published binding against an independent authenticated observation and the durable acknowledgement. Match issue, item, field, option, actor grant, request digest and revision.

## Independent acceptance

With an isolated populated fixture, accept one current acknowledgement. Reject a substituted item, stale revision, missing receipt, incomplete response and writer self-attestation. Confirm a pending operation stays in Backlog until verified. Count zero reader writes.

Attach a failing baseline and passing replay with exact build, pinned inputs, observed effects and measured effort. Start with isolated tests. This defect alone cannot close #1402.

## Stop conditions

Stop if the available read transport cannot establish the required facts. No token expansion, production reads, writer changes or status shortcuts. A hosted populated read remains a separate milestone check. An unavailable observation is a failed check. Stop at four agent-hours per defect including reviews. Report the failing boundary and seek owner direction before expanding scope.

## Review gates

- [x] Grok XPR accepted the exact story design.
- [x] Separate Grok XPR accepted the exact implementation plan before implementation.
- [x] Grok XPR accepted each PR at its current head before merge. Verify required CI and independent reviews. Renew review after changes.

Advisory consultations do not satisfy these gates. Owner authorized #1448 delivery using [formal direct sessions](plan/direct-review.md). See [delivery record](plan/delivery-checklist.md). No migration apply or cutover.

[Recovery milestones](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1402/plan/2026-12-25-recovery.md)

## Delivery

Linked PR [#1453](https://github.com/kburson/aitm/pull/1453) merged as 015952247. [Signed delivery record](retro/close.md) · [Installed replay](plan/replay.md)

## Agent Cost

| Agent or sample | Duration ms | Cached input tokens | New input tokens | Output tokens | Provider USD | Billed USD |
|---|---:|---:|---:|---:|---:|---:|
| Codex author, SAR and closure | Unknown | Unknown | Unknown | Unknown | Unknown | Unknown |
| Grok 4.7 High design XPR round 1 | 191440 | 8832 | 16247 | 14346 | 0.04181524 | Unknown |
| Grok 4.7 High design XPR round 2 | 121995 | 24960 | 20674 | 9907 | 0.0385118 | Unknown |
| Grok 4.7 High plan XPR round 1 | 310753 | 8832 | 16994 | 27879 | 0.06993052 | Unknown |
| Grok 4.7 High plan XPR round 2 | 137059 | 25728 | 35269 | 12258 | 0.053363 | Unknown |
| Grok 4.7 High source XPR round 1 | 239104 | 8832 | 25024 | 21618 | 0.06261848 | Unknown |
| Known subtotal | 1000351 | 77184 | 114208 | 86008 | 0.26623904 | Unknown |

Partial coverage. Provider-reported Grok usage separates input and cache reads. Reasoning is included in output. Durations are CLI reports and may overlap. No independent billing or complete Codex attribution.
