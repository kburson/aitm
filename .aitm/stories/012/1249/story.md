---
schema: "aitm.story/v0"
id: 1249
title: "[Adoption] Prove recovery and cut AITM over before the next delivery wave"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1249"
parent: 1243
children: []
blocking: []
created: "2026-12-18T00:29:11Z"
updated: "2026-12-18T00:33:44.197Z"
estimate: {"agent-hours": 5, "size": "M", "scope": "preliminary implementation"}
priority: "P1"
origin: ".aitm/stories/012/1243/story.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1248]
last-branch: "planning"
---

# [Adoption] Prove recovery and cut AITM over before the next delivery wave

Parent #1243 · P1 · Rank 60 · M · Preliminary 5 implementation agent-hours. Prioritize before the next delivery wave.

Qualify the integrated build and migrate AITM under explicit activation authority with a tested recovery path.

Blocked by #1248.

## Acceptance criteria

- [ ] Prove leaf and epic delivery, blocked close, partial writes, crash recovery, reopen, unauthorized edits and both operator resolutions. Test rollback before live mutation.
- [ ] Rebuild from reviewed trunk, refresh the migration basis, capture restore points and verify approval scope. Stop on any unresolved mandatory requirement.
- [ ] Verify all fourteen results, native receipts and board readback on an approved pilot. Retain evidence and release the next delivery wave only after acceptance.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1243/design/self-adoption.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1243/plan/implementation.md) · [Review history](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1243/plan/reviews/decisions.md)

This is bootstrap planning. Re-estimate before native pickup and respect the configured leaf limit. Production activation requires separate authorization.
