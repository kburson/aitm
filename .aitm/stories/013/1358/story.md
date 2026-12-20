---
schema: "aitm.story/v0"
id: 1358
title: "Local 2 · Resolve an existing story without migrating its history"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1358"
parent: 1356
rank: 20
children: []
blocking: [1359]
created: "2026-12-20T00:33:33Z"
updated: "2026-12-20T05:00:35Z"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation"}
priority: "P2"
origin: ".aitm/stories/013/1356/plan/implementation.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1357]
last-branch: "planning"
---

# Local 2 · Resolve an existing story without migrating its history

Resolve #1239, its parent and direct blocker relationships against existing GitHub and v0 records.

**Draft for owner review.** Backlog only. No implementation authorization. Parent #1356 · P2 · 4 preliminary agent-hours. Requires #1357.

[Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/013/1356/plan/implementation.md) · [Read-only spike #1363](https://github.com/kburson/aitm/issues/1363) · [Target #1239](https://github.com/kburson/aitm/issues/1239)

**Entry gate.** Require the installed read proof from #1357 and the preceding story’s acceptance before pickup.

## Acceptance

- [ ] Bind stable IDs, source, planning, scope and graph. Check both directions of #1 → #1239 and #1239 → #1240.
- [ ] Pin raw body and acceptance digests, title, state, relationship IDs, board values, source and all six planning files. Ignore comment-only timestamps. A missing reverse hint must preserve the declared edge and hold verification.
- [ ] Show the two historical discrepancies. Require exact, reviewed local acknowledgements for the draft event and rank difference. Never erase either record or infer approval from #1363.
- [ ] Reject ambiguity, stale acceptance, unresolved relationships and unrelated identities without allocating a story or rewriting history.

No migration, duplicate identity, hosted activation, multi-customer rollout or changes to #1239's acceptance criteria.
