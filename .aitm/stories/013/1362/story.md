---
schema: "aitm.story/v0"
id: 1362
title: "Local 6 · Rehearse the installed workflow on #1239 and hand off"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1362"
parent: 1356
rank: 60
children: []
blocking: []
created: "2026-12-20T00:33:36Z"
updated: "2026-12-20T05:00:35Z"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation"}
priority: "P2"
origin: ".aitm/stories/013/1356/plan/implementation.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1361]
last-branch: "planning"
---

# Local 6 · Rehearse the installed workflow on #1239 and hand off

Qualify identity and baseline unit evidence for #1239 from a fresh installation. This is a tooling rehearsal only.

**Draft for owner review.** Backlog only. No implementation authorization. Parent #1356 · P2 · 4 preliminary agent-hours. Requires #1361.

[Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/013/1356/plan/implementation.md) · [Read-only spike #1363](https://github.com/kburson/aitm/issues/1363) · [Target #1239](https://github.com/kburson/aitm/issues/1239)

**Entry gate.** Require the installed read proof from #1357 and the preceding story’s acceptance before pickup.

## Acceptance

- [ ] Use the guide alone to verify build provenance, the installed read session, exact acknowledged discrepancies, identity, links and the baseline Core unit result. A unit pass alone is insufficient.
- [ ] Demonstrate one attempt per check, restart verification, no duplicate execution, stale holds, conflict handling, isolation and recovery on disposable copies.
- [ ] Compare before and after GitHub, Project 24 and planning evidence for #1, #1239 and #1240. Prove no duplicate lifecycle, lost history or changed refs.
- [ ] Archive a sanitized qualification note with every gate, teardown and limitations. Leave #1239 open for its separate export contract, implementation, D2 and Viewer handoff.

No migration, duplicate identity, hosted activation, multi-customer rollout or changes to #1239's acceptance criteria.
