---
schema: "aitm.story/v0"
id: 762
title: "[External adapters H02 follow-up] Route live CI incident and advisory evidence through typed REST"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/762"
parent: 642
children: []
blocking: [695, 777]
blocked-by: [668]
created: "2026-12-03T06:41:23Z"
updated: "2026-12-03T07:44:25Z"
estimate: {"agent-hours": 3.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route live CI incident and advisory evidence through typed REST

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/762)

Part of #642 and the accepted external-interface contract. A source audit after #668 found live CI advisory and incident intake still construct the legacy verifier GitHub command path instead of the typed evidence adapter.

**Interface** · CI incident/advisory GitHub REST reads
**Estimate** · 3 active hours
**Delivery target** · One PR directly to `trunk`
**Prerequisite** · #668 typed evidence REST
**Blocks** · #695 integration topology reconciliation

- [ ] Route live `tools/ci/ci_advisory.py` and `tools/ci/ci_incident.py` reads through the selected typed evidence REST boundary. Reuse typed resource, pagination and archive operations and add narrowly scoped operations only where missing. Keep incident and advisory policy, readback, and provenance handling outside transport.
- [ ] Verify live-entrypoint composition with credentialless transport fixtures. Preserve exact repository and provider response validation, archive custody, stale/current decisions, pagination completeness and refusal outcomes. Perform no live mutations or new credentialed test calls.
- [ ] Identify any still-needed legacy verifier command usage separately. Run focused normalized results, signed candidate CI and exact landed trunk verification.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T07:48:15Z` and the exact landed tree.
