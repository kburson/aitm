---
schema: "aitm.story/v0"
id: 1357
title: "Local 1 · Identify the private build and read current project inputs"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/1357"
parent: 1356
rank: 10
children: []
blocking: [1358]
created: "2026-12-20T00:33:33Z"
updated: "2026-12-20T05:21:16Z"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation"}
priority: "P2"
origin: ".aitm/stories/013/1356/plan/implementation.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: []
last-branch: "planning"
---

# Local 1 · Identify the private build and read current project inputs

Prove the private build and a one-shot GET-only reader in a fresh process, following #1363. The selected local GitHub CLI login may have write permissions.

**Owner authorized #1357 only.** [PR #1364](https://github.com/kburson/aitm/pull/1364) · [Qualification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/013/1357/retro/qualification.md). Parent #1356 · P2 · 4 preliminary agent-hours.

[Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/013/1356/plan/implementation.md) · [Read-only spike #1363](https://github.com/kburson/aitm/issues/1363) · [Target #1239](https://github.com/kburson/aitm/issues/1239)

## Acceptance

- [ ] Check build and executable digests, repository, policy, origin and local versus remote heads. Reject stale PATH selections and missing objects.
- [ ] Use the installed GitHub adapter’s fixed REST operations through an explicitly approved CLI account. No Core activation, provider fallback, caller paths, GraphQL, POST, token extraction or new credential storage.
- [ ] Validate the 15 GET invocations, actor at both ends, 60-second deadline, numeric Project 24 fields, issue, parent, both dependency directions and refs. Reject every write before dispatch. Hold on incomplete, paginated, expired or changed inputs.
- [ ] Record fresh installed proof outside the source checkout before releasing the dependency on #1358–#1362. If the four-hour cap is at risk, split build provenance from reader qualification and keep the gate closed until both pass.

No migration, duplicate identity, hosted activation, multi-customer rollout or changes to #1239's acceptance criteria.
