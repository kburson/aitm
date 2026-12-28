---
schema: "aitm.story/v0"
id: 1101
title: "[Core Recovery] Observe recovered delivery and replay authored sign-off"
kind: "story"
state: done
linked-pr: "https://github.com/kburson/aitm/pull/1109"
issue: "https://github.com/kburson/aitm/issues/1101"
parent: 487
children: []
blocking: [57]
blocked-by: [1100]
created: "2026-12-09T12:15:56Z"
updated: "2026-12-09T16:55:31Z"
last-branch: "planning"
estimate: {"agent-hours": 3.0, "size": "S"}
priority: "P1"
origin: ".aitm/stories/004/487/plan/2026-12-09-recovery-prerequisites.md"
files: {"draft": "draft.md", "events": "events.jsonl", "design": [], "plan": ["plan/2026-12-08-recovery-signoff.md", "plan/2026-12-08-recovery-signoff-jit.json", "plan/reviews/2026-12-08-recovery-signoff-jit.md", "plan/reviews/2026-12-09-pr-1109-local-verification.md", "plan/reviews/2026-12-09-pr-1109-native-proof-index.json", "plan/reviews/2026-12-09-pr-1109-frozen-history-negatives.json", "plan/reviews/2026-12-09-pr-1109-live-refusals.json", "plan/2026-12-08-pr-1109-hosted.json", "plan/2026-12-08-pr-1109-verifier-review.json"], "attachments": []}
expansions: []
trips: []
---

# [Core Recovery] Observe recovered delivery and replay authored sign-off

Use the exact activated recovery proof for observation-only C39 Git delivery and atomic authored C42 sign-off. Replay original and replacement close operations from their exact evidence, preserving prior closure, timing and source. Keep C40 and C41 delivery mutation fenced.

This prerequisite supports #57. [Authorized recovery scope](https://github.com/kburson/aitm/blob/planning/.aitm/stories/004/487/plan/2026-12-09-recovery-prerequisites.md)

## Estimate

**3 agent-hours**, size S, P1. Ready-for-plan leaf estimate. JIT replaces it if the accepted plan will not fit in four hours. This figure is an estimate, not measured actual time.
