---
schema: "aitm.story/v0"
id: 1114
title: "[Core C28 CLI] Accept --to for promote and demote"
kind: "story"
state: done
linked-pr: "https://github.com/kburson/aitm/pull/1118"
issue: "https://github.com/kburson/aitm/issues/1114"
parent: 487
children: []
blocking: [66, 1113]
blocked-by: [37, 67]
created: "2026-12-09T20:18:31Z"
updated: "2026-12-09T22:27:08Z"
last-branch: "planning"
priority: "P1"
origin: ".aitm/stories/004/487/plan/2026-12-09-cli-compatibility-prerequisites.md"
files: {"draft": "draft.md", "events": "events.jsonl", "design": [], "plan": ["plan/2026-12-08-cli-compat-c28.md", "plan/2026-12-08-cli-compat-c28-jit.json", "plan/reviews/2026-12-08-cli-compat-c28-jit.md", "plan/reviews/2026-12-09-pr-1118-local-verification.md", "plan/reviews/2026-12-09-pr-1118-native-proof-index.json", "plan/2026-12-08-pr-1118-hosted.json", "plan/2026-12-08-pr-1118-verifier-review.json"], "attachments": []}
expansions: []
trips: []
---

# [Core C28 CLI] Accept --to for promote and demote

Restore installed promote and demote --to as a compatibility spelling for --target, with identical state, holder, reason and authorization semantics.

This producer supports #66. [Authorized scope](https://github.com/kburson/aitm/blob/planning/.aitm/stories/004/487/plan/2026-12-09-cli-compatibility-prerequisites.md)
