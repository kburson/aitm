---
schema: "aitm.story/v0"
id: 1097
title: "[Core Recovery] Pin ordinary unverified closure source and configure evidence reopen"
kind: "story"
state: done
linked-pr: "https://github.com/kburson/aitm/pull/1105"
issue: "https://github.com/kburson/aitm/issues/1097"
parent: 487
children: []
blocking: [57, 1098]
blocked-by: [1091]
created: "2026-12-09T12:12:35Z"
updated: "2026-12-09T13:03:54Z"
last-branch: "planning"
estimate: {"agent-hours": 3.9, "size": "S"}
priority: "P1"
origin: ".aitm/stories/004/487/plan/2026-12-09-recovery-prerequisites.md"
files: {"draft": "draft.md", "events": "events.jsonl", "design": [], "plan": ["plan/2026-12-08-recovery-terminal.md", "plan/2026-12-08-recovery-terminal-jit.json", "plan/reviews/2026-12-08-recovery-terminal-jit.md", "plan/2026-12-09-pr-1105-candidate.json", "plan/2026-12-08-pr-1105-hosted.json", "plan/2026-12-08-pr-1105-verifier-review.json", "plan/reviews/2026-12-08-pr-1105-source-round-1.md", "plan/2026-12-09-pr-1105-replacement-candidate.json", "plan/reviews/2026-12-08-pr-1105-round-1-disposition.md", "plan/reviews/2026-12-09-pr-1105-source-replacement-native.md"], "attachments": []}
expansions: []
trips: []
---

# [Core Recovery] Pin ordinary unverified closure source and configure evidence reopen

Retain the exact ordinary work ref, terminal commit and tree on an eligible authored unverified close. Authenticate that checkpoint from the original close operation. Admit a distinct configured evidence-only terminal to Review edge without changing normal Review entry or older closure history.

This prerequisite supports #57. [Authorized recovery scope](https://github.com/kburson/aitm/blob/planning/.aitm/stories/004/487/plan/2026-12-09-recovery-prerequisites.md)

## Estimate

**3.9 agent-hours**, size S, P1. Accepted plan estimate in plan/2026-12-08-recovery-terminal.md. Hosted CI wait stays outside this figure. This figure is an estimate, not measured actual time.
