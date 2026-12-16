---
schema: "aitm.story/v0"
id: 1202
title: "[Metrics 03] Enroll delivery sessions at pickup and recover missed boundaries"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/1202"
parent: 1199
children: []
blocking: [1203]
blocked-by: [1200]
created: "2026-12-16T03:03:42Z"
updated: "2026-12-16T16:31:30.363Z"
last-branch: "planning"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation effort"}
priority: "P2"
origin: ".aitm/stories/011/1199/story.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
---

# [Metrics 03] Enroll delivery sessions at pickup and recover missed boundaries

[GitHub issue #1202](https://github.com/kburson/aitm/issues/1202) · [Parent #1199](https://github.com/kburson/aitm/issues/1199) · In review

[Delivery checklist](plan/delivery-checklist.md)

## Outcome

Capture the first accepted work request before research, delegation or implementation. Extend session-owned capture from #468 and the delivery recorder from #1141.

Parent #1199 · In review · P2 · M · Preliminary estimate of 4 implementation agent-hours.

**Blocked by** #1200

## Acceptance criteria

- [ ] Bind project, story, session, attempt, actor and clock origin before the first scoped action. Respect existing enrollment and privacy settings. An unavailable observer reports a capture gap.
- [ ] Record requests for approval, responses, work continuing during a pause, terminal delivery notification and durable acknowledgments. Separate issue closure from final communication.
- [ ] Restart after a lost acknowledgment and replay without duplicating or re-dating events. Detect missing starts, terminal flushes, clock reversal and a session switching stories.

## Verification and handoff

Provide a sanitized enrollment trace and recovery tests. Keep unrelated sessions and native logs outside published records.

At pickup, review the scope, estimate, execution strategy and file ownership. Start with isolated unit tests and controlled clocks or provider fakes. Use integration tests only at external API boundaries. Retain sanitized evidence and document any missing coverage.
