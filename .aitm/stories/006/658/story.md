---
schema: "aitm.story/v0"
id: 658
title: "[External adapters F01] Put Core workspace reads and writes behind a filesystem port"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/658"
parent: 642
children: []
blocking: [659, 660, 662, 664, 763, 764]
blocked-by: [647]
created: "2026-12-02T14:36:51Z"
updated: "2026-12-03T03:53:01Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Put Core workspace reads and writes behind a filesystem port

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/658)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · OS filesystem
**Estimate** · 4 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · C03

## Scope

Select a filesystem implementation for confined reads, create-only publication and atomic replacement without exposing raw descriptors to workflow code.

Primary locations: packages/aitm-core/src/aitm_core/store/workspace.py, packages/aitm-core/src/aitm_core/store/sync.py.

## Acceptance

- [ ] Test final and parent symlink refusal, concurrent destination preservation and expected bytes on supported hosts.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T03:51:29Z` and the exact landed tree.
