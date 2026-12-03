---
schema: "aitm.story/v0"
id: 755
title: "[External adapters C04 prerequisite] Calibrate Linux Git process accounting on an isolated runner"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/755"
parent: 642
children: []
blocking: [694, 782]
blocked-by: [647]
created: "2026-12-03T06:14:24Z"
updated: "2026-12-03T07:05:24Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Calibrate Linux Git process accounting on an isolated runner

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/755)

Part of #642 and its accepted external-interface contract. The #627 historical Git process receipts are available, but the collector and Linux bootstrap source are absent from the retained artifacts. #694 needs a reproducible, fail-closed observer as an input.

**Interface** · Linux Git process observation
**Estimate** · 4 active hours
**Delivery target** · One PR directly to `trunk`
**Prerequisite** · #647 external-call ownership guard
**Blocks** · #694 aggregate Git qualification

- [ ] Create a small calibratable observer for a disposable Linux test command. Observe actual successful Git process executions by selected binary identity and descendant lifecycle from collection/setup through teardown/drain. Keep existing containment and host permissions.
- [ ] Prove absolute selected Git is observed after a child strips tracing environment variables. Distinguish a failed exec and a non-Git process. Reject truncated, unattributed or otherwise insufficient traces. Keep raw arguments and credentials out of durable receipts.
- [ ] Bind the normalized receipt to the source, host and selected binary, and distinguish test phases, named witness, exits and unknown observations. Prove the observer on an exact Linux candidate, including the required native containment probe where supported.
- [ ] Keep lane selection, aggregate budget enforcement and macOS/Windows observation qualification in #694. Run exact-candidate CI and verify the landed source.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T07:04:58Z` and the exact landed tree.
