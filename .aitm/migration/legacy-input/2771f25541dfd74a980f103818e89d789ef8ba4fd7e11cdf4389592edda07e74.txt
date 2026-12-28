---
schema: "aitm.story/v0"
id: 1083
title: "[Core Spike] Qualify admitted verification for Spike deliverables"
kind: "story"
state: done
linked-pr: "https://github.com/kburson/aitm/pull/1087"
issue: "https://github.com/kburson/aitm/issues/1083"
parent: 487
children: []
blocking: [52, 1084]
blocked-by: [1082]
created: "2026-12-09T03:36:51Z"
updated: "2026-12-09T05:04:07Z"
last-branch: "planning"
priority: "P1"
origin: ".aitm/stories/004/487/plan/2026-12-08-spike-prerequisites.md"
files: {"draft": "draft.md", "events": "events.jsonl", "design": [], "plan": ["plan/2026-12-08-spike-execution.md", "plan/2026-12-08-spike-execution-jit.json", "plan/reviews/2026-12-08-spike-execution-jit.md", "plan/2026-12-08-pr-1087-candidate.json", "plan/2026-12-08-pr-1087-hosted.json", "plan/2026-12-08-pr-1087-verifier-review.json"], "attachments": []}
expansions: []
trips: []
---

# [Core Spike] Qualify admitted verification for Spike deliverables

## Scope

Capture exact branchless baseline and artifact bytes, prepare through C34, run through C32 admission and the C35 selected lane, and retain durable authenticated evidence. Prove stale binding, changed bytes, and failed execution cannot qualify.

This repair is a prerequisite for [#52](https://github.com/kburson/aitm/issues/52). See the [authorized split](https://github.com/kburson/aitm/blob/planning/.aitm/stories/004/487/plan/2026-12-08-spike-prerequisites.md) and the [source assessment](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/52/plan/2026-12-08-c45-prerequisite-assessment.md). Apply pinned JIT and exact verification and review on the EP18 integration branch.
