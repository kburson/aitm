---
schema: "aitm.story/v0"
id: 861
title: "[External adapters G02 bootstrap follow-up] Select the Git ref adapter for Core bootstrap"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/861"
parent: 695
children: []
blocking: [695]
blocked-by: [650]
created: "2026-12-04T02:10:04Z"
updated: "2026-12-04T02:10:04Z"
estimate: {"agent-hours": 2.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Select the Git ref adapter for Core bootstrap

Sub-issue of #695 within #642. The G02 adapter prerequisite #650 is Done.

Use the existing Git ref transaction adapter for expected-absent creation in
Core bootstrap. Preserve the worktree exclusion gate, literal ref selection,
recovery proposal and retry behavior. Reuse the native G02 ref witness and
the fake-backed bootstrap workflow. Retire the one matching legacy fingerprint.

[Delivery PR #862](https://github.com/kburson/aitm/pull/862).

[Exact source acceptance](plan/source-review.md).

[Delivery sign-off and Actual](retro/delivery.md).
