---
schema: "aitm.story/v0"
id: 1102
title: "[Core Recovery] Accept an authored Plan on a provisional attempt"
kind: "story"
state: done
linked-pr: "https://github.com/kburson/aitm/pull/1112"
issue: "https://github.com/kburson/aitm/issues/1102"
parent: 487
children: []
blocking: [67, 1103]
blocked-by: [65]
created: "2026-12-09T12:18:26Z"
updated: "2026-12-09T19:45:04Z"
last-branch: "planning"
estimate: {"agent-hours": 3.0, "size": "S"}
priority: "P1"
origin: ".aitm/stories/004/487/plan/2026-12-09-recovery-prerequisites.md"
files: {"draft": "draft.md", "events": "events.jsonl", "design": [], "plan": ["plan/2026-12-08-recovery-provisional-plan.md", "plan/2026-12-08-recovery-provisional-plan-jit.json", "plan/reviews/2026-12-08-recovery-provisional-plan-jit.md", "plan/reviews/2026-12-09-pr-1112-local-verification.md", "plan/reviews/2026-12-09-pr-1112-native-proof-index.json", "plan/2026-12-08-pr-1112-hosted.json", "plan/2026-12-08-pr-1112-verifier-review.json", "plan/reviews/2026-12-08-pr-1112-source-round-1.md", "plan/reviews/2026-12-08-pr-1112-coverage-round-1.json", "plan/reviews/2026-12-08-pr-1112-hosted-round-1.json", "plan/reviews/2026-12-08-pr-1112-verifier-round-1.json", "plan/reviews/2026-12-08-pr-1112-local-round-1.md", "plan/reviews/2026-12-08-pr-1112-native-proof-round-1.json", "plan/reviews/2026-12-08-pr-1112-round-1-disposition.md"], "attachments": []}
expansions: []
trips: []
---

# [Core Recovery] Accept an authored Plan on a provisional attempt

Permit the exact installed authored Plan and independent C26 acceptance sequence on an active, unbound advisory provisional attempt. Qualify C31 and planning authority for those scoped operations, preserve attempt and clock, and retain stale acceptance and concurrent authored conflict holds.

This prerequisite supports #67. [Authorized recovery scope](https://github.com/kburson/aitm/blob/planning/.aitm/stories/004/487/plan/2026-12-09-recovery-prerequisites.md)

## Estimate

**3 agent-hours**, size S, P1. Ready-for-plan leaf estimate. JIT replaces it if the accepted plan will not fit in four hours. This figure is an estimate, not measured actual time.
