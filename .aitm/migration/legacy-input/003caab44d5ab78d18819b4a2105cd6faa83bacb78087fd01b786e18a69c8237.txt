---
schema: "aitm.story/v0"
id: 865
title: "[External adapters R10 worker follow-up] Select the category sweep worker supervisor"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/865"
parent: 695
children: []
blocking: [695]
blocked-by: [688]
created: "2026-12-04T02:25:17Z"
updated: "2026-12-04T02:25:17Z"
estimate: {"agent-hours": 3.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Select the category sweep worker supervisor

Reuse the existing native signal and failure witnesses for the selected
Python worker supervisor. Inject a fake for nonempty lane routing,
exact arguments, filtered environment and failure propagation. Preserve
the existing process group cleanup and retire the precise legacy launch
fingerprint for category sweep supervision.

[Delivery PR #867](https://github.com/kburson/aitm/pull/867).

[Exact source acceptance](plan/source-review.md).

[Delivery sign-off and Actual](retro/delivery.md).
