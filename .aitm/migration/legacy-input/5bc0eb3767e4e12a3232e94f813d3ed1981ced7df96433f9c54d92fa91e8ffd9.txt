---
schema: "aitm.story/v0"
id: 863
title: "[External adapters G02 budget follow-up] Seed the linked checkout index without a Git launch"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/863"
parent: 694
children: []
blocking: [694]
blocked-by: [833]
created: "2026-12-04T02:19:48Z"
updated: "2026-12-04T02:19:48Z"
estimate: {"agent-hours": 2.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Seed the linked checkout index without a Git launch

Use exact stage-zero index bytes and the tracked file as setup for the
existing G02 linked checkout witness. Keep actual selected Git worktree
discovery, successful and stale transactions, dirty file and index
preservation. Use an independent Git index readback outside the measured
witness. Demonstrate five complete starts on calibrated Linux. The
previous exact landed source passed the witness at six and failed the
five-start probe. Keep the combined and macOS requirements in force.

[Delivery PR #864](https://github.com/kburson/aitm/pull/864).

[Exact source acceptance](plan/source-review.md).

[Delivery sign-off and Actual](retro/delivery.md).
