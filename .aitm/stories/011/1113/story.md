---
schema: "aitm.story/v0"
id: 1113
title: "[Core C29 CLI] Accept --of for duplicate"
kind: "story"
state: done
linked-pr: "https://github.com/kburson/aitm/pull/1119"
issue: "https://github.com/kburson/aitm/issues/1113"
parent: 487
children: []
blocking: [66]
blocked-by: [38, 1114]
created: "2026-12-09T20:18:30Z"
updated: "2026-12-09T22:41:30Z"
last-branch: "planning"
priority: "P1"
origin: ".aitm/stories/004/487/plan/2026-12-09-cli-compatibility-prerequisites.md"
files: {"draft": "draft.md", "events": "events.jsonl", "design": [], "plan": ["plan/2026-12-08-cli-compat-c29.md", "plan/2026-12-08-cli-compat-c29-jit.json", "plan/reviews/2026-12-08-cli-compat-c29-jit.md", "plan/reviews/2026-12-09-pr-1119-local-verification.md", "plan/reviews/2026-12-09-pr-1119-native-proof-index.json", "plan/2026-12-08-pr-1119-hosted.json", "plan/2026-12-08-pr-1119-verifier-review.json"], "attachments": []}
expansions: []
trips: []
---

# [Core C29 CLI] Accept --of for duplicate

Restore installed duplicate --of as a compatibility spelling for --replacement, with identical replacement, reason, holder and cycle checks. Preserve supersede’s existing option contract.

This producer supports #66. [Authorized scope](https://github.com/kburson/aitm/blob/planning/.aitm/stories/004/487/plan/2026-12-09-cli-compatibility-prerequisites.md)
