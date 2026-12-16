---
schema: "aitm.story/v0"
id: 1211
title: "[Metrics 12] Exclude incompatible measurements from effort calibration"
kind: "story"
state: "done"
linked-pr: "https://github.com/kburson/aitm/pull/1226"
issue: "https://github.com/kburson/aitm/issues/1211"
parent: 1199
children: []
blocking: []
blocked-by: [1207]
created: "2026-12-16T03:03:52Z"
updated: "2026-12-16T22:42:12.251Z"
last-branch: "planning"
estimate: {"agent-hours": 3, "size": "S", "scope": "preliminary implementation effort"}
priority: "P2"
origin: ".aitm/stories/011/1199/story.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
---

# [Metrics 12] Exclude incompatible measurements from effort calibration

[GitHub issue #1211](https://github.com/kburson/aitm/issues/1211) · [Parent #1199](https://github.com/kburson/aitm/issues/1199) · Done

[Delivery checklist](plan/delivery-checklist.md)

[Linked PR #1226](https://github.com/kburson/aitm/pull/1226) · [Delivery, activity and signoff](retro/delivery.md)

## Outcome

Provide #523 with a reproducible eligibility decision for every candidate estimate and outcome. Keep data quality independent of model implementation.

Parent #1199 · Done · P2 · S · Preliminary estimate of 3 implementation agent-hours.

**Blocked by** #1207

## Acceptance criteria

- [x] Require an authenticated pre-work effort estimate, matching scope and units, final close lineage, complete attributed effort and stable evidence version. Exclude elapsed-only or mixed-scope pairs.
- [x] Reject imputed estimates, historical reconstructions, cancellation placeholders, incomplete attribution, duplicated parent and child samples, and shared windows posing as independent labels. Preserve rejection reasons.
- [x] Prove a valid synthetic effort pair is admitted, the #522 historical corpus retains its zero eligible training rows under existing evidence, and corrections cannot leak into a frozen evaluation set.

## Verification and handoff

Publish a versioned selection report and negative fixtures. Leave sample sufficiency, holdout evaluation and model activation to #523.

At pickup, review the scope, estimate, execution strategy and file ownership. Start with isolated unit tests and controlled clocks or provider fakes. Use integration tests only at external API boundaries. Retain sanitized evidence and document any missing coverage.
