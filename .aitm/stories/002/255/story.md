---
schema: "aitm.story/v0"
id: 255
title: "[M6 V08] Add a read-only Discuss handoff"
kind: "story"
state: done
linked-pr: "https://github.com/kburson/aitm/pull/1172"
issue: "https://github.com/kburson/aitm/issues/255"
parent: 247
children: []
blocking: [256]
blocked-by: [251]
created: "2026-11-12T00:32:59Z"
updated: "2026-12-14T05:25:13Z"
last-branch: "planning"
estimate: {"agent-hours": 2.5, "size": null, "scope": "proposed implementation estimate"}
priority: "P2"
origin: ".aitm/stories/002/247/plan/2026-11-11-247-m6-viewer-decomposition.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
---

# [M6 V08] Add a read-only Discuss handoff

**Done** · [Private completion and Agent Cost](retro/2026-12-13-delivery.md). Earlier requirements below are historical where superseded by the local delivery scope.

[GitHub issue #255](https://github.com/kburson/aitm/issues/255) · [M6 #247](../247/story.md) · [Decomposition section](../247/plan/2026-11-11-247-m6-viewer-decomposition.md#v08-255)

Proposed implementation estimate **2.5 agent-hours**. Internal predecessors: #251.

Released Core C18 Discuss context and suggested-command contract, or a separately qualified owning harness handoff at JIT.

## Original acceptance criteria

- Offer a copyable supported Discuss handoff for an admitted story and applicable historical context. Preserve the exact story scope and fail clearly when unsupported.
- The viewer generates an authorized command or link through the supported contract. It does not start a conversation, execute a shell or send story context on click.
- Test unavailable provider or story, safe argument handling, privacy and keyboard access.

Require an independently reviewed and accepted item-specific JIT implementation plan at pickup. Recheck source, prerequisites, scope, file ownership and estimate then.

## Private pickup

[Accepted local and CI plan](../247/plan/2026-12-13-local/README.md). Use private #72. No deployment. V09 verifies synthetic CI and local recovery only.

## Private completion

[Linked PR #1172](https://github.com/kburson/aitm/pull/1172) · [Delivery, scope and Agent Cost](retro/2026-12-13-delivery.md). Completed on private Core #72. The approved local scope supersedes earlier hosting and release requirements. #1171 retains deferred work.
