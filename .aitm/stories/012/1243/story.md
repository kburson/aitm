---
schema: "aitm.story/v0"
id: 1243
title: "[Epic] AITM self-adoption and housekeeping activation"
kind: "epic"
state: "dev"
issue: "https://github.com/kburson/aitm/issues/1243"
parent: 1
rank: 320
children: [1244, 1245, 1246, 1247, 1248, 1249]
blocking: [1260]
created: "2026-12-18T00:29:02Z"
updated: "2026-12-19T06:48:46.117Z"
estimate: {"agent-hours": 44, "size": "Epic", "scope": "sum of six children"}
priority: "P1"
origin: ".aitm/stories/012/1237/retro/delivery.md"
files: {"draft": null, "events": "events.jsonl", "design": ["design/self-adoption.md"], "plan": ["plan/implementation.md"], "attachments": []}
expansions: []
trips: []
blocked-by: []
last-branch: "planning"
---

# [Epic] AITM self-adoption and housekeeping activation

Parent #1 · P1 · Rank 320 · Epic · Preliminary 44 implementation agent-hours across six children. Prioritize before the next delivery wave.

Qualify all 14 guards on an approved pilot outside #1243–#1249 before the next delivery wave. Native Done applies to that pilot and later AITM work. Close all seven bootstrap issues manually without inventing native history. Preserve planning history and operator control over GitHub discrepancies.

## Acceptance criteria

- [ ] Prove installed end-to-end leaf and epic delivery on the approved external pilot only. Keep #1243–#1249 on the recorded manual closeout route with no native history. Complete all six children with independent reviews, CI and evidence. Demonstrate blocked close, recovery and rollback.
- [ ] Commit aitm.default.toml and aitm.user.toml. The user file fully replaces the default when present. Qualify the default alone too.
- [ ] Verify all seven existing Project 24 Disposition choices. Detect external drift, show both values and obtain a decision before either side changes.
- [ ] Activate only after verified readback and approval of the live scope. Preserve #1176 for governed PR mutations. No public release or automatic backfill.

## Delivery order

1. #1244 · Install and qualify a reversible private AITM build · 3 h
2. #1245 · Reconcile legacy planning history and rehearse migration · 10 h
3. #1246 · Connect governed GitHub housekeeping and external drift detection · 12 h
4. #1247 · Bind Project 24 fields, evidence sources and outcome policies · 6 h
5. #1248 · Commit default and user TOML and gate native Done on all 14 guards · 8 h
6. #1249 · Prove recovery and cut AITM over before the next delivery wave · 5 h

Start #1244 first. Then #1245, #1246 and #1247 may proceed in parallel. #1248 integrates their results before #1249 qualifies activation. Keep the next delivery wave on hold until the pilot passes and activation is accepted.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1243/design/self-adoption.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1243/plan/implementation.md) · [Review history](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1243/plan/reviews/decisions.md)

This is bootstrap planning. Re-estimate before native pickup and respect the configured leaf limit. Production activation requires separate authorization.

## Installation roadmap · December 19, 2026

**Activation remains on hold.** Keep #1243 at rank 320 and #1249 in Dev. The existing budget is historical. The accepted roadmap schedules 8 qualification sessions (27h) and 5 migration and signoff sessions (14h) inside #1249. Forecast only, excluded from new story totals.

The earlier private pilot is held. Preserve its evidence. Paired interruption lacks policy authority. First obtain a recorded owner decision on using a fresh disposable pilot for qualification. Approval of these documents grants no live window or production cutover. Rebuild and re-freeze against the updated planning history. Sign off #1249 before #1243.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/design/2026-12-19-1-installation-design.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-installation.md) · [Delivery index](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-delivery-index.md)
