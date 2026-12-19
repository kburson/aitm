---
schema: "aitm.story/v0"
id: 1305
title: "[Epic] M10 · Adopt historical and in-flight work with defensible evidence"
kind: "epic"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1305"
parent: 1
rank: 420
children: [1306, 1307, 1308, 1309, 1310, 1311, 1312]
blocking: [1313, 1325]
created: "2026-12-19T06:45:31Z"
updated: "2026-12-19T06:48:46.117Z"
estimate: {"agent-hours": 28, "size": "Epic", "scope": "sum of children"}
priority: "P3"
origin: ".aitm/stories/000/1/plan/2026-12-19-1-installation.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1299]
last-branch: "planning"
---

# [Epic] M10 · Adopt historical and in-flight work with defensible evidence

Parent #1 · P3 · Rank 420 · Epic · 28 agent-hours

Requires #1299. All new delivery waits for #1243 closeout and the next-wave decision.

## Release acceptance

- [ ] Import a closed issue and active PR twice. Preserve dates and blanks. Accept a valid prior review and block a stale approval.
- [ ] Deliver all 7 child stories and verify the installed release outside the checkout.
- [ ] Prove recovery and retain the private evidence package required by the plan.

## Ordered scope

- M10.1 · Validate a frozen adoption batch before mutation (4h)
- M10.2 · Capture the immutable adoption boundary (4h)
- M10.3 · Import historical closure without reopening (4h)
- M10.4 · Bind active work to its observed state (4h)
- M10.5 · Credit qualifying prior reviews only (4h)
- M10.6 · Handle historical data gaps in guards and reports (4h)
- M10.7 · Recover and audit an interrupted adoption (4h)

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/design/2026-12-19-1-installation-design.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-installation.md) · [Delivery index](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-delivery-index.md)

Roadmap documents accepted by Claude Opus 5.5. Backlog only. No pickup or live change approved.

## Child issues

- [#1306](https://github.com/kburson/aitm/issues/1306) · M10.1 · Validate a frozen adoption batch before mutation
- [#1307](https://github.com/kburson/aitm/issues/1307) · M10.2 · Capture the immutable adoption boundary
- [#1308](https://github.com/kburson/aitm/issues/1308) · M10.3 · Import historical closure without reopening
- [#1309](https://github.com/kburson/aitm/issues/1309) · M10.4 · Bind active work to its observed state
- [#1310](https://github.com/kburson/aitm/issues/1310) · M10.5 · Credit qualifying prior reviews only
- [#1311](https://github.com/kburson/aitm/issues/1311) · M10.6 · Handle historical data gaps in guards and reports
- [#1312](https://github.com/kburson/aitm/issues/1312) · M10.7 · Recover and audit an interrupted adoption
