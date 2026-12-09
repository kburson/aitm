---
schema: "aitm.story/v0"
id: 1085
title: "[Core Spike] Verify Spike archive delivery and atomic sign-off"
kind: "story"
state: done
linked-pr: "https://github.com/kburson/aitm/pull/1092"
issue: "https://github.com/kburson/aitm/issues/1085"
parent: 487
children: []
blocking: [52]
blocked-by: [1084]
created: "2026-12-09T03:37:22Z"
updated: "2026-12-09T07:07:06Z"
last-branch: "planning"
priority: "P1"
origin: ".aitm/stories/004/487/plan/2026-12-08-spike-prerequisites.md"
files: {"draft": "draft.md", "events": "events.jsonl", "design": [], "plan": ["plan/2026-12-08-spike-closeout.md", "plan/2026-12-08-spike-closeout-jit.json", "plan/reviews/2026-12-08-spike-closeout-jit.md", "plan/2026-12-08-pr-1092-candidate.json", "plan/reviews/2026-12-09-pr-1092-initial-ci.json", "plan/reviews/2026-12-09-pr-1092-ci-disposition.md", "plan/reviews/2026-12-09-pr-1092-local-verification.md", "plan/2026-12-08-pr-1092-replacement-candidate.json", "plan/2026-12-08-pr-1092-replacement-local.json", "plan/reviews/2026-12-09-pr-1092-replacement-native.md", "plan/2026-12-08-pr-1092-hosted.json", "plan/2026-12-08-pr-1092-verifier-review.json"], "attachments": []}
expansions: []
trips: []
---

# [Core Spike] Verify Spike archive delivery and atomic sign-off

## Scope

Compose the installed Spike archive route and exact-target observation with atomic authored sign-off, retained proof, and restart replay. Prove missing or stale archive data, changed bytes, and mismatched authority hold completion.

This repair is a prerequisite for [#52](https://github.com/kburson/aitm/issues/52). See the [authorized split](https://github.com/kburson/aitm/blob/planning/.aitm/stories/004/487/plan/2026-12-08-spike-prerequisites.md) and the [source assessment](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/52/plan/2026-12-08-c45-prerequisite-assessment.md). Apply pinned JIT and exact verification and review on the EP18 integration branch.
