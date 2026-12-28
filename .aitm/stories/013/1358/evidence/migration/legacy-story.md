---
schema: "aitm.story/v0"
id: 1358
title: "Local 2 · Resolve an existing story without migrating its history"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1358"
parent: 1356
rank: 20
children: []
blocking: [1359]
created: "2026-12-20T00:33:33Z"
updated: "2026-12-20T14:54:59Z"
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

Owner approved the revised #1356 plan and #1358 pickup after #1357 passed. P2 · 4 agent-hours. Report qualification before successors.

[Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/013/1356/plan/implementation.md) · [Read-only spike #1363](https://github.com/kburson/aitm/issues/1363) · [Target #1239](https://github.com/kburson/aitm/issues/1239)

**Entry gate.** Require the installed read proof from #1357 and the preceding story’s acceptance before pickup.

## Acceptance

- [x] Bind stable IDs, source, planning, scope and graph. Check both directions of #1 → #1239 and #1239 → #1240.
- [x] Pin raw body and acceptance digests, title, state, relationship IDs, board values, source and all six planning files. Ignore comment-only timestamps. A missing reverse hint must preserve the declared edge and hold verification.
- [x] Show the two historical discrepancies. Require exact, reviewed local acknowledgements for the draft event and rank difference. Never erase either record or infer approval from #1363.
- [x] Reject ambiguity, stale acceptance, unresolved relationships and unrelated identities without allocating a story or rewriting history.

No migration, duplicate identity, hosted activation, multi-customer rollout or changes to #1239's acceptance criteria.

Delivered through [PR #1365](https://github.com/kburson/aitm/pull/1365) at 468f7aa886fbdf726f96e6196581346938575580. [Installed qualification and limitations](https://github.com/kburson/aitm/blob/planning/.aitm/stories/013/1358/retro/qualification.md). Independent SAR and XPR, trusted verification and integrated rehearsal passed. Both historical differences remain held by default. No successor pickup.

## Agent Cost

| Actor | Cached input | New input | Output | Reported USD | Billed USD |
| --- | ---: | ---: | ---: | ---: | ---: |
| Codex | Unknown | Unknown | Unknown | Unknown | Unknown |
| Grok 4.7 · 2674ca83c | 8,832 | 19,781 | 12,143 | 0.03972424 | Unknown |

Codex usage cannot be attributed separately. No inferred total.
