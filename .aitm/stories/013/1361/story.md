---
schema: "aitm.story/v0"
id: 1361
title: "Local 5 · Recheck evidence against current authorities at use"
kind: "story"
state: "develop"
issue: "https://github.com/kburson/aitm/issues/1361"
parent: 1356
rank: 50
children: []
blocking: [1362]
created: "2026-12-20T00:33:35Z"
updated: "2026-12-21T00:26:55Z"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation"}
priority: "P2"
origin: ".aitm/stories/013/1356/plan/implementation.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1360]
last-branch: "planning"
---

# Local 5 · Recheck evidence against current authorities at use

Expose the local checks in Core and make the consumer refresh inputs before reporting evidence as current.

Owner approved the revised #1356 plan and #1361 pickup after #1360 passed. P2 · 4 agent-hours. Report qualification before successors.

[Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/013/1356/plan/implementation.md) · [Read-only spike #1363](https://github.com/kburson/aitm/issues/1363) · [Target #1239](https://github.com/kburson/aitm/issues/1239)

**Entry gate.** Require the installed read proof from #1357 and the preceding story’s acceptance before pickup.

## Acceptance

- [ ] Take two new complete observations per assessment. Check prior evidence before reporting success. Reject missing authority, inconsistent heads, material changes and rewritten ancestry.
- [ ] Permit a stable unrelated descendant only with all six pinned files unchanged. Even incidental #1 file edits hold. Comment-only timestamp changes do not. Test both cases.
- [ ] Prove replay rechecks current authorities and cannot create evidence or grant new credit. Surface failure, stale and unavailable separately. Never transition, publish, merge or close.

No migration, duplicate identity, hosted activation, multi-customer rollout or changes to #1239's acceptance criteria.
