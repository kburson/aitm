---
schema: "aitm.story/v0"
id: 1210
title: "[Metrics 11] Qualify capture and reporting on representative deliveries"
kind: "story"
state: "develop"
linked-pr: "https://github.com/kburson/aitm/pull/1227"
issue: "https://github.com/kburson/aitm/issues/1210"
parent: 1199
children: []
blocking: []
blocked-by: [1208, 1209]
created: "2026-12-16T03:03:51Z"
updated: "2026-12-16T23:03:32.288Z"
last-branch: "planning"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation effort"}
priority: "P2"
origin: ".aitm/stories/011/1199/story.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
---

# [Metrics 11] Qualify capture and reporting on representative deliveries

[GitHub issue #1210](https://github.com/kburson/aitm/issues/1210) · [Parent #1199](https://github.com/kburson/aitm/issues/1199) · Done

[Delivery checklist](plan/delivery-checklist.md)

[Linked PR #1227](https://github.com/kburson/aitm/pull/1227) · [Delivery, activity and signoff](retro/delivery.md)

## Outcome

Demonstrate automatic capture from pickup through delivery on authorized real work, alongside repeatable controlled cases. Verify results independently of the reporting implementation.

Parent #1199 · Done · P2 · M · Preliminary estimate of 4 implementation agent-hours.

**Blocked by** #1208, #1209

## Acceptance criteria

- [x] Cover sequential work, parallel isolated agents with a handoff, and a shared batch. Include independent review, CI delay, approval during other work, interruption and a post-merge retry. Capture real run identifiers and document any missing scenario.
- [x] Compare independent timestamps and provider receipts with the pinned closeout, board readback and local viewer. Reconcile durations before rounding, verify token arithmetic and distinguish unsupported billing. Keep synthetic and retrospective inputs separate.
- [x] Demonstrate safe replay and an intentionally incomplete capture. Require a gap reason and failed qualification for unsupported claims. Report latency, overlap and unclassified time without inferring savings.

## Verification and handoff

Publish sanitized run evidence, expected-versus-observed values and a pass or hold decision. No public deployment is needed.

At pickup, review the scope, estimate, execution strategy and file ownership. Start with isolated unit tests and controlled clocks or provider fakes. Use integration tests only at external API boundaries. Retain sanitized evidence and document any missing coverage.

## Live qualification PASS · 2026-12-17

[Three signed runs, raw timing formulas, token totals and controls](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1210/plan/live.md). The private receipt inbox, board adapter and local viewer reconciled. Historical and incomplete runs remain excluded. Billing and whole-epic Actual remain unverified. No production activation, deployment or training approval.
