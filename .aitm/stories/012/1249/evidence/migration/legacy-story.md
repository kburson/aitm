---
schema: "aitm.story/v0"
id: 1249
title: "[Adoption] Prove recovery and cut AITM over before the next delivery wave"
kind: "story"
state: "dev"
issue: "https://github.com/kburson/aitm/issues/1249"
parent: 1243
children: []
blocking: []
created: "2026-12-18T00:29:11Z"
updated: "2026-12-19T06:48:46.117Z"
estimate: {"agent-hours": 8, "size": "L", "scope": "3 entry and 5 live bootstrap hours"}
priority: "P1"
origin: ".aitm/stories/012/1243/story.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1248]
last-branch: "planning"
---

# [Adoption] Prove recovery and cut AITM over before the next delivery wave

Parent #1243 · P1 · Rank 60 · L · Revised bootstrap budget of 8 agent-hours. Track 3 entry hours separately (installed checks, pilot and recovery, freeze preparation and review) from 5 live hours. Original estimate was 5 live hours. Prioritize before the next delivery wave.

Qualify all 14 guards on an approved pilot outside #1243–#1249 before the next delivery wave. Native Done applies to that pilot and later AITM work. Close all seven bootstrap issues manually without inventing native history. Require activation authority and a tested recovery path. Re-estimate entry checks separately from the five live hours.

Prerequisite #1248 delivered via #1256.

## Acceptance criteria

- [ ] Prove installed end-to-end leaf and epic delivery on the approved external pilot only. Keep #1243–#1249 on the recorded manual closeout route with no native history. Test blocked close, partial writes, crash recovery, reopen, unauthorized edits, both operator resolutions and rollback before live mutation.
- [ ] Rebuild from reviewed trunk, refresh the migration basis, capture restore points and verify approval scope. Stop on any unresolved mandatory requirement.
- [ ] Verify all fourteen results, native receipts and board readback on an approved pilot. Retain evidence and release the next delivery wave only after acceptance.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1243/design/self-adoption.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1243/plan/implementation.md) · [Review history](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1243/plan/reviews/decisions.md)

This is bootstrap planning. Re-estimate before native pickup and respect the configured leaf limit. Production activation requires separate authorization.

[Operator card](retro/operator-card.md) for the fresh pilot. Trunk `f4c112179` only. The candidate archive route stays unmerged.

## Entry checkpoint

[Entry tooling PR #1257](https://github.com/kburson/aitm/pull/1257) merged to trunk. [Source review](plan/reviews/source.md) and [partial entry evidence](retro/entry.md) accepted by Grok 4.7. [Review iterations and outstanding gates](plan/reviews/entry.md) · [Agent Cost to date](retro/agent-cost.md).

The three-hour entry estimate was recorded in planning 62abdc4b5 before the Dev transition. Keep native pilot proof, final rehearsal and cutover open. Manual history preparation and external archive approval remain pending. No production switch or next wave authorization.

## Installation roadmap · December 19, 2026

**Activation remains on hold.** Keep #1243 at rank 320 and #1249 in Dev. The existing budget is historical. The accepted roadmap schedules 8 qualification sessions (27h) and 5 migration and signoff sessions (14h) inside #1249. Forecast only, excluded from new story totals.

The earlier private pilot is held. Preserve its evidence. Paired interruption lacks policy authority. The owner [approved a fresh disposable pilot for qualification only](retro/renewal.md). Approval of these documents grants no live window or production cutover. Rebuild and re-freeze against the updated planning history. Sign off #1249 before #1243.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/design/2026-12-19-1-installation-design.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-installation.md) · [Delivery index](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-delivery-index.md)

## Research before implementation

The owner requested evidence before choosing a fix. These independent spikes leave the six-child scope of #1243 unchanged. Each has a two-hour research limit. Record inconclusive results and consider leaving the code unchanged. No proposed refactor is approved.

- [#1344](../../013/1344/story.md) Can Core recover a completed GitHub projection after restart?
- [#1345](../../013/1345/story.md) Can a lost issuance reply cause a duplicate GitHub issue?
- [#1346](../../013/1346/story.md) Does migration leave usable links to archived stories?

The [research review](../../013/1346/retro/execution.md) passed. Empty graduation replay does not prove projection completion. Core prevented duplicate sends in the tested path. The archive candidate produced dangling references that also blocked unrelated links. Keep the implementation proposal parked pending an owner decision.
