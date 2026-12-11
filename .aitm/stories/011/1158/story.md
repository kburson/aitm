---
schema: "aitm.story/v0"
id: 1158
title: "[Core] Preserve the Core laptop timing gates"
kind: "story"
state: test
linked-pr: "https://github.com/kburson/aitm/pull/1160"
issue: "https://github.com/kburson/aitm/issues/1158"
parent: 491
children: []
blocking: [69, 71]
blocked-by: [68]
created: "2026-12-11T12:50:15Z"
updated: "2026-12-11T13:04:52Z"
estimate: {"agent-hours": 3.0, "size": "S"}
priority: "P1"
files: {"events":"events.jsonl","design":["design/2026-12-11-1158-laptop-timing-design.md"],"plan":["plan/2026-12-11-1158-laptop-timing.md"]}
---

# [Core] Preserve the Core laptop timing gates

P1/S, rank 15. #68 is delivered. This story must land before #69 rebuilds the exact wheel and enters the exact sibling source set for #71. The implementing Codex agent owns delivery and closure.

[Design](design/2026-12-11-1158-laptop-timing-design.md) · [Implementation plan](plan/2026-12-11-1158-laptop-timing.md) · [Disposable feasibility measurements](plan/reference-transition-spike.json)

[Independent design and plan acceptance](plan/reviews/2026-12-11-exact-review.md)

[Test checkpoint and candidate](plan/pr-1160-candidate.json)
