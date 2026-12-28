---
schema: "aitm.story/v0"
id: 819
title: "[External adapters H02 replay controls follow-up] Read trusted CI replay controls through selected filesystem"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/819"
parent: 642
children: []
blocking: [695, 830, 841]
blocked-by: [777]
created: "2026-12-03T12:19:08Z"
updated: "2026-12-03T12:35:09Z"
estimate: {"agent-hours": 2.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Read trusted CI replay controls through selected filesystem

Part of #642 and required for #695. Depends on #777. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 2 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Use selected regular-file reads for replay workflow, Python gate and policy bytes. Preserve exact local/provider comparison and fail closed for incomplete or unsafe inputs. Keep replay policy in credentialless fake-backed tests and reuse native filesystem evidence.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T12:34:55Z` and the exact landed tree.
