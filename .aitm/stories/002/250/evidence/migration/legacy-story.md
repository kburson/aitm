---
schema: "aitm.story/v0"
id: 250
title: "[M6 V03] Serve the local viewer from private Core #72"
kind: "story"
state: done
linked-pr: "https://github.com/kburson/aitm/pull/1172"
issue: "https://github.com/kburson/aitm/issues/250"
parent: 247
children: []
blocking: [251]
blocked-by: []
created: "2026-11-12T00:32:56Z"
updated: "2026-12-14T05:25:05Z"
last-branch: "planning"
estimate: {"agent-hours": 10, "scope": "V03a 3.5, V03c 3.5, V03b 3"}
priority: "P2"
origin: ".aitm/stories/002/247/plan/2026-11-11-247-m6-viewer-decomposition.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
---

# [M6 V03] Serve the local viewer from private Core #72

**Done** · [Private completion and Agent Cost](retro/2026-12-13-delivery.md). Earlier requirements below are historical where superseded by the local delivery scope.

[GitHub issue #250](https://github.com/kburson/aitm/issues/250) · [M6 #247](../247/story.md) · [Decomposition section](../247/plan/2026-11-11-247-m6-viewer-decomposition.md#v03-250)

Proposed implementation estimate **3.75 agent-hours**. Internal predecessors: None within M6.

M1 released Core #72, versioned index/read/export contracts and installed consumer support.

## Original acceptance criteria

- Pin a released Core export, generate TypeScript types from its JSON Schema and test supported/unsupported versions and malformed input.
- Read one consistent local index snapshot through the supported interface. Package a static viewer shell and expose a loopback-only local entry point through the released extension API without Node at runtime.
- Verify a clean install, schema mismatch and missing data failures, local origin isolation, and reproducible export by pin. Establish viewer build checks required by repository policy before product TypeScript delivery.

Require an independently reviewed and accepted item-specific JIT implementation plan at pickup. Recheck source, prerequisites, scope, file ownership and estimate then.

## Private pickup

[Accepted local and CI plan](../247/plan/2026-12-13-local/README.md). Use private #72. No deployment. V09 verifies synthetic CI and local recovery only.

## Private completion

[Linked PR #1172](https://github.com/kburson/aitm/pull/1172) · [Delivery, scope and Agent Cost](retro/2026-12-13-delivery.md). Completed on private Core #72. The approved local scope supersedes earlier hosting and release requirements. #1171 retains deferred work.
