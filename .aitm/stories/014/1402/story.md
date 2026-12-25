---
schema: "aitm.story/v0"
id: 1402
title: "[Defect] Require real self-adoption evidence before releasing the next wave"
kind: "epic"
state: "dev"
issue: "https://github.com/kburson/aitm/issues/1402"
parent: 1
rank: 349
priority: "P1"
children: [1420, 1421, 1422, 1428, 1429, 1431, 1433, 1435, 1437, 1445, 1446, 1447, 1448, 1449]
blocking: [1260]
blocked-by: [1399, 1400, 1445, 1446, 1447, 1448, 1449]
created: "2026-12-22T13:35:45Z"
updated: "2026-12-25T03:13:18Z"
last-branch: "planning"
estimate: {"agent-hours": null, "size": null}
origin: "https://github.com/kburson/aitm/issues/1243"
files: {"draft": null, "events": "events.jsonl", "design": ["design/adoption.md"], "plan": ["plan/preflight.md", "plan/local.md", "plan/results.md", "plan/split.md", "plan/reviews.md", "plan/offline.md", "plan/delivery-checklist.md", "plan/2026-12-23-1402-acceptance-gaps.md", "plan/2026-12-24-1402-resumption.md", "plan/2026-12-25-recovery.md"], "attachments": []}
expansions: []
trips: []
---

# [Defect] Require real self-adoption evidence before releasing the next wave

Parent #1 · P1 · Rank 349 · Defect from #1243 · Original offline estimate 12 agent-hours · Later windows unestimated

**Recovery intake · December 25, 2026.** Five P0 defects are in Backlog under this epic. Pair #1445 and #1446, then #1447 and #1448, then #1449. Demonstrate the accumulated product after each pair or five working days, whichever comes first, and after the final repair. Every story design and implementation plan needs its own accepted Grok XPR before implementation. Every PR requires Grok XPR on the current head before merge. No live or implementation authority follows from intake. #1260 stays blocked until verified real adoption.

[Recovery milestones and acceptance limits](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1402/plan/2026-12-25-recovery.md) · [Project theme and lessons](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/design/2026-12-25-composable-sdlc.md)

**Historical checkpoint · December 24, 2026.** All nine children through #1437 are closed and Done. Installed offline parent and child recovery passed with synthetic services. Hosted delivery, migration and real adoption remain open. #1399 and #1400 are closed. #1176 owns automated PR operations separately. #1260 stays blocked. Execution requires a separately approved child. [Current evidence, blockers and next decision](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1402/plan/2026-12-24-1402-resumption.md).

#1249 and #1243 were marked Delivered on December 19 using a packaged walk and a disposable host fixture. Neither demonstrated activation in kburson/aitm. Preserve both closures. The real planning streams still record Dev. #1260 must use the native workflow.

- [ ] Reproduce the false positive. A fixture, a closed issue and a configured guard list cannot satisfy installed runtime acceptance. Require all 14 guard results, authoritative receipts and fresh independent reads. Prove that an incomplete close is blocked before irreversible effects and that interrupted first delivery recovers by observation without duplicate sends. Qualify one delivered cycle per native leaf and parent. Keep delivered reopen, reversal, restoration of blockers on reopen and a second cycle disabled until independently qualified. Preserve the original delivery history. A disputed close holds affected work.
- [ ] Qualify installed epic and leaf delivery on approved disposable resources. An already approved manual merge may supply delivery evidence after independent verification of the exact PR, base, head, review, CI and landed content. Keep automated PR mutations disabled. #1176 owns their separate qualification. Freeze only after independent review, verified restore, fully classified migration inventory and specific live authorization. Enforce writer suppression, immutable inputs and expected-tip publication. Where GitHub offers no conditional update, allow one authorized writer in a bounded window to project verified native facts to explicitly enumerated pilot targets. Require separate explicit approval before applying this exception to any real target. Record the exact operation, actor, prior value, intended value and readback. Recheck immediately before sending, stop other known writers, verify independently after each effect and audit again after publication. On drift, unknown outcome or missing receipt, hold the affected operation and reconcile by observation. Never retry blindly or accept a matching display alone as delivery proof.
- [ ] Verify real repository identity, Project 24, installed launcher, policy, history, native readbacks and recovery. Sign the evidence and reject stale baselines. Refresh #1260 plan and JIT before Dev. Split operational windows into separately approved work as needed.

[Original acceptance](https://github.com/kburson/aitm/blob/19272643b/.aitm/stories/012/1243/design/self-adoption.md) · [Pilot evidence](https://github.com/kburson/aitm/blob/9f67dbd71/.aitm/stories/012/1249/retro/operator-card.md)

[Installed evidence and repair sequence](https://github.com/kburson/aitm/blob/41b1c074c3900e9494055c327f729d424b07f078/.aitm/stories/000/1/plan/2026-12-22-adoption-and-release.md)

[Read-only dependency check](https://github.com/kburson/aitm/blob/9b245f1184e8e2cd060dbfa577a020a906267eb7/.aitm/stories/014/1402/plan/preflight.md) · Historical preflight. On December 23 the owner removed the #1176 prerequisite and restored the original manual merge provision. All native adoption gates remain.

[Approved offline split](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1402/plan/split.md) · #1420 → #1421 → #1422. [Reviewed local findings](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1402/plan/results.md). Native adoption remains open.

[Owner scope amendment](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1421/plan/amendment.md) · #1421 covers interrupted recovery and preserved proof. The first-cycle amendment below supersedes the earlier hosted reopen requirement. The additional repair split was withdrawn. No live authority.

**Owner-approved first-cycle amendment · December 23, 2026** · [Scope, risks and exclusions](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1402/design/adoption.md#first-cycle-amendment). For the disposable private repository only, allow independently documented exact-head approval, exact CI, manual merge and independent verification of the resulting parents, tree and target in place of unavailable host enforcement. Keep all available rules. Hold on missing evidence or unexpected writes. This does not clear the separate installed planning-branch readiness check. Never report manual status as applied protection.

The single-writer exception can lose a concurrent external edit. Only explicitly approved, reconstructible projections qualify. No pilot, repairs or real writes are authorized by this amendment.

**Aggregate validation** · 3.7703 observed agent-hours including children, partial coverage. [Evidence, cost and remaining adoption gates](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1402/retro/aggregate.md)
