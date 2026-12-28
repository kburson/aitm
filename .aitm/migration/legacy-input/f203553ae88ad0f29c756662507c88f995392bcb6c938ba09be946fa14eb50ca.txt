---
schema: "aitm.story/v0"
id: 1098
title: "[Core Recovery] Open and consume single-use evidence authority"
kind: "story"
state: done
linked-pr: "https://github.com/kburson/aitm/pull/1106"
issue: "https://github.com/kburson/aitm/issues/1098"
parent: 487
children: []
blocking: [57, 1099]
blocked-by: [1097]
created: "2026-12-09T12:13:01Z"
updated: "2026-12-09T14:18:58Z"
last-branch: "planning"
estimate: {"agent-hours": 3.0, "size": "S"}
priority: "P1"
origin: ".aitm/stories/004/487/plan/2026-12-09-recovery-prerequisites.md"
files: {"draft": "draft.md", "events": "events.jsonl", "design": [], "plan": ["plan/2026-12-08-recovery-custody.md", "plan/2026-12-08-recovery-custody-jit.json", "plan/reviews/2026-12-08-recovery-custody-jit.md", "plan/reviews/2026-12-09-pr-1106-local-verification.md", "plan/reviews/2026-12-09-pr-1106-native-proof-index.json", "plan/2026-12-08-pr-1106-hosted.json", "plan/2026-12-08-pr-1106-verifier-review.json", "plan/reviews/2026-12-08-pr-1106-source-round-1.md", "plan/reviews/2026-12-09-pr-1106-replacement-native.md", "plan/reviews/2026-12-09-pr-1106-replacement-native-proof-index.json", "plan/reviews/2026-12-08-pr-1106-round-1-disposition.md"], "attachments": []}
expansions: []
trips: []
---

# [Core Recovery] Open and consume single-use evidence authority

Use the qualified terminal checkpoint and committed evidence edge to reopen the same attempt. Publish and consume one scoped evidence holder in anchored planning, retain original generation and timing lineage, and fence stale, repeated, foreign and mutating requests. Provide the installed reopen and evidence-bind paths.

This prerequisite supports #57. [Authorized recovery scope](https://github.com/kburson/aitm/blob/planning/.aitm/stories/004/487/plan/2026-12-09-recovery-prerequisites.md)

## Estimate

**3 agent-hours**, size S, P1. Ready-for-plan leaf estimate. JIT replaces it if the accepted plan will not fit in four hours. This figure is an estimate, not measured actual time.
