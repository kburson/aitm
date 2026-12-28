---
schema: "aitm.story/v0"
id: 1356
title: "[Epic] Use installed Core locally with the existing #1239 backlog"
kind: "epic"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1356"
parent: 1
children: [1357, 1358, 1359, 1360, 1361, 1362]
blocking: []
created: "2026-12-20T00:33:22Z"
updated: "2026-12-25T18:49:52Z"
estimate: {"agent-hours": 23, "size": "Epic", "scope": "sum of children"}
priority: "P2"
origin: ".aitm/stories/013/1355/retro/findings.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": ["plan/implementation.md"], "attachments": []}
expansions: []
trips: []
blocked-by: []
last-branch: "planning"
rank: 660
---

# [Epic] Use installed Core locally with the existing #1239 backlog

Qualify installed Core for advisory identity and baseline unit checks on the existing #1239 records. Keep the original story and lifecycle.

**Plan approved at [969e5548f](https://github.com/kburson/aitm/blob/969e5548f47719b40cfb3376c0061de2074c03d9/.aitm/stories/013/1356/plan/implementation.md).** All six qualifications passed. #1239 remains open. Parent #1 · P2 · 23 preliminary agent-hours across six stories.

[Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/013/1356/plan/implementation.md) · [Read-only spike #1363](https://github.com/kburson/aitm/issues/1363) · [Target #1239](https://github.com/kburson/aitm/issues/1239)

## Acceptance

- [x] Require #1357’s fresh installed GET-only proof before #1358–#1362. Accept the trusted local account boundary only for advisory checks.
- [x] Require a fresh operator to verify the private build, identity and graph, run the baseline Core units and demonstrate safe replay, conflict handling, freshness and unchanged authorities. A green unit suite alone cannot complete this epic.
- [x] Record the handoff and leave #1239 open. Its export implementation, D2 qualification and Viewer handoff remain separate. Keep existing review, CI, verification and manual disposition.

No migration, duplicate identity, hosted activation, multi-customer rollout or changes to #1239's acceptance criteria.

## Delivered sequence

1. #1357
2. #1358
3. #1359
4. #1360
5. #1361
6. #1362

Final qualification via [PR #1370](https://github.com/kburson/aitm/pull/1370). [All six delivery records and handoff](https://github.com/kburson/aitm/blob/planning/.aitm/stories/013/1356/retro/qualification.md). Private single-operator advisory checks only. Actual 2.7145 hours is a partial child rollup.

## Agent Cost

| Actor | Cached input | New input | Output | Reported USD | Billed USD |
| --- | ---: | ---: | ---: | ---: | ---: |
| Codex | Unknown | Unknown | Unknown | Unknown | Unknown |
| Grok 4.7 · recorded child reviews | 89,472 | 251,092 | 137,614 | 0.46668536 | Unknown |

Partial rollup of the six child tables. Do not add these figures to the child totals. Separate planning and unattributed usage remain unknown.
