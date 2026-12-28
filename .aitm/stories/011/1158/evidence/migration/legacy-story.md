---
schema: "aitm.story/v0"
id: 1158
title: "[Core] Preserve the Core laptop timing gates"
kind: "story"
state: done
linked-pr: "https://github.com/kburson/aitm/pull/1160"
issue: "https://github.com/kburson/aitm/issues/1158"
parent: 491
children: []
blocking: [69, 71]
blocked-by: [68]
created: "2026-12-11T12:50:15Z"
updated: "2026-12-12T19:36:35Z"
estimate: {"agent-hours": 3.0, "size": "S"}
priority: "P1"
files: {"events":"events.jsonl","design":["design/2026-12-11-1158-laptop-timing-design.md"],"plan":["plan/2026-12-11-1158-laptop-timing.md"]}
---

# [Core] Preserve the Core laptop timing gates

P1/S, rank 15. #68 is delivered. This story must land before #69 rebuilds the exact wheel and enters the exact sibling source set for #71. The implementing Codex agent owns delivery and closure.

[Design](design/2026-12-11-1158-laptop-timing-design.md) · [Implementation plan](plan/2026-12-11-1158-laptop-timing.md) · [Disposable feasibility measurements](plan/reference-transition-spike.json)

[Independent design and plan acceptance](plan/reviews/2026-12-11-exact-review.md)

[Test checkpoint and candidate](plan/pr-1160-candidate.json)

The reference transition and installed read checks passed. Every guarded unit test completed in all attempts. The current laptop unit timing gate still holds this candidate. The unmodified build also missed during the diagnostic under current load. Await an available quiet window on the named laptop to rerun the unchanged fixture. [First attempt](plan/pr-1160-reference-attempt-1.json) · [Comparison](plan/pr-1160-laptop-load-diagnostic.json) · [Retry](plan/pr-1160-reference-attempt-2.json)

Exact hosted CI and Core CI passed on the recorded base and head. The laptop timing hold remains. [Hosted receipt](plan/pr-1160-hosted-pass.json)

[Reference timing closeout](retro/2026-12-12-1158-reference-timing-closeout.md).
