# Backlog priority and rank readback

[AITM-PY Backlog](https://github.com/users/kburson/projects/24) verified at `2026-12-04T17:55:23+00:00`.
All 30 delivery items in Backlog with blank Priority received a verified Priority and Rank.
P1 advances delivery operations or an accepted release dependency. P2 covers feature delivery
and scoped qualification. P3 covers optional work after the current release dependencies.

Ranks are local to the owning epic, as recorded in the [product rank scale](2026-11-27-product-rank-scale.md).
The first standalone pickup for refinement is #468. The first newly prioritized TIA package item
is #515. #493 follows its existing P1 child order, starting with #519. Preserve all existing
release, dependency, and story pickup gates. Formal M6 implementation follows M1. Starting
the Viewer preview early requires its existing sequencing authorization.

[#418](https://github.com/kburson/aitm/issues/418) is the standing category sweep advisory.
It retains its advisory rank of 150 outside the delivery-item set.

## Standalone stories

| Rank | Priority | Item | Rationale | Open native prerequisites |
| ---: | :---: | --- | --- | --- |
| 100 | P1 | [#468](https://github.com/kburson/aitm/issues/468) Make session-owned effort capture and closeout routine in everyday chats | Routine session capture and closeout improves the evidence available in everyday AITM delivery. | — |
| 110 | P2 | [#469](https://github.com/kburson/aitm/issues/469) Extend pinned effort pricing to the Claude models used for reviews | Add the pricing basis for the Claude models used in reviews so mixed-provider Cost reports can distinguish priced and unpriced usage. | — |
| 115 | P2 | [#866](https://github.com/kburson/aitm/issues/866) Report story clock time, idle time, agent effort, and cost | Build on the shipped timing dashboard and session receipts. Reconcile clock, idle and engaged effort after #642. | — |
| 120 | P2 | [#467](https://github.com/kburson/aitm/issues/467) Qualify live session-owned Claude Code parent and child accounting | Qualify the macOS foreground parent and child route and prevent double-counting delegated work. | — |
| 130 | P2 | [#466](https://github.com/kburson/aitm/issues/466) Qualify live session-owned Claude Code accounting on Linux | Extend the existing Claude accounting support to the scoped Linux supervised route. | — |
| 140 | P3 | [#264](https://github.com/kburson/aitm/issues/264) Add epic dependency maps for planning and the story viewer | Add dependency navigation after the released Core and M6 contracts are available. | — |

## Product epic sequence

| Rank | Priority | Item | Rationale | Open native prerequisites |
| ---: | :---: | --- | --- | --- |
| 240 | P1 | [#492](https://github.com/kburson/aitm/issues/492) [Epic] TIA package | Deliver the planned separately versioned TIA package. | — |
| 250 | P1 | [#493](https://github.com/kburson/aitm/issues/493) [Epic] Agent Cost Capture package | Match the P1 Cost package children and unlock live Cost integration #230. | — |
| 260 | P1 | [#524](https://github.com/kburson/aitm/issues/524) [Epic] M2 GitHub provider and first hosted delivery | Enable hosted delivery on released Core and the narrow source access needed by M7. | [#72](https://github.com/kburson/aitm/issues/72) |
| 270 | P2 | [#247](https://github.com/kburson/aitm/issues/247) [Epic] M6 Viewer | Deliver the Viewer after the applicable Core, Cost and M2 contracts. | [#2](https://github.com/kburson/aitm/issues/2) |
| 280 | P2 | [#522](https://github.com/kburson/aitm/issues/522) [Epic] M7 History import and validated corpus | Build validated history for audit and the later M8 estimation work after released Core and #525. | [#525](https://github.com/kburson/aitm/issues/525), [#72](https://github.com/kburson/aitm/issues/72) |
| 290 | P3 | [#523](https://github.com/kburson/aitm/issues/523) [Epic] M8 Adaptive agent-effort estimation rubric | Optional adaptive calibration follows the validated corpus, native Actual and released Core. | [#522](https://github.com/kburson/aitm/issues/522), [#229](https://github.com/kburson/aitm/issues/229), [#72](https://github.com/kburson/aitm/issues/72), [#51](https://github.com/kburson/aitm/issues/51) |

## TIA package

| Rank | Priority | Item | Rationale | Open native prerequisites |
| ---: | :---: | --- | --- | --- |
| 10 | P1 | [#515](https://github.com/kburson/aitm/issues/515) [TIA package] Extract portable input and inventory configuration | Establish the portable inputs and inventory first. | — |
| 20 | P1 | [#516](https://github.com/kburson/aitm/issues/516) [TIA package] Preserve selected/full/fallback policy evidence | Preserve decision evidence once portable inputs exist. | [#515](https://github.com/kburson/aitm/issues/515) |
| 30 | P1 | [#517](https://github.com/kburson/aitm/issues/517) [TIA package] Expose installed selector and advisory command | Expose the installed selector after policy evidence is stable. | [#516](https://github.com/kburson/aitm/issues/516) |
| 40 | P1 | [#518](https://github.com/kburson/aitm/issues/518) [TIA package] Qualify wheel and publish independently | Qualify and deliver the wheel after the package children. | [#517](https://github.com/kburson/aitm/issues/517) |

## M2 source access

| Rank | Priority | Item | Rationale | Open native prerequisites |
| ---: | :---: | --- | --- | --- |
| 10 | P1 | [#525](https://github.com/kburson/aitm/issues/525) [M2] Qualify read-only legacy source access for M7 | Take the bounded source-access slice once Core #72 is released. It unlocks M7 without waiting for all hosted workflows. | [#72](https://github.com/kburson/aitm/issues/72) |

## M6 Viewer

| Rank | Priority | Item | Rationale | Open native prerequisites |
| ---: | :---: | --- | --- | --- |
| 10 | P2 | [#249](https://github.com/kburson/aitm/issues/249) [M6 V01] Build the pinned read-only preview data | Build the pinned preview input first. Early implementation requires the existing sequencing authorization. | — |
| 15 | P2 | [#250](https://github.com/kburson/aitm/issues/250) [M6 V03] Consume released Core exports and serve the local viewer | Establish the released Core consumer and local viewer shell when #72 is available. | — |
| 20 | P2 | [#248](https://github.com/kburson/aitm/issues/248) [M6 V02] Render and qualify the downloadable preview bundle | Render the preview only after its pinned input. | [#249](https://github.com/kburson/aitm/issues/249) |
| 25 | P2 | [#251](https://github.com/kburson/aitm/issues/251) [M6 V04] Show story progress, hierarchy and detail | Build the story view on the local viewer shell. | [#250](https://github.com/kburson/aitm/issues/250) |
| 30 | P2 | [#252](https://github.com/kburson/aitm/issues/252) [M6 V05] Show timing, Cost and evidence coverage in the local viewer | Combine the two paths for timing, Cost, and coverage. This unblocks later parity checks. | [#251](https://github.com/kburson/aitm/issues/251), [#248](https://github.com/kburson/aitm/issues/248) |
| 32 | P2 | [#253](https://github.com/kburson/aitm/issues/253) [M6 V06] Show workflow flow history | Add workflow history once story views exist. | [#251](https://github.com/kburson/aitm/issues/251) |
| 34 | P2 | [#254](https://github.com/kburson/aitm/issues/254) [M6 V07] Show evidence summaries, bumps and retrospectives | Expose evidence summaries and retrospectives on the existing story view. | [#251](https://github.com/kburson/aitm/issues/251) |
| 36 | P2 | [#255](https://github.com/kburson/aitm/issues/255) [M6 V08] Add a read-only Discuss handoff | Add the Discuss handoff before hosted qualification. | [#251](https://github.com/kburson/aitm/issues/251) |
| 40 | P2 | [#256](https://github.com/kburson/aitm/issues/256) [M6 V09] Qualify a static hosted build with synthetic data | Qualify the synthetic hosted build once its view features are ready. | [#255](https://github.com/kburson/aitm/issues/255), [#254](https://github.com/kburson/aitm/issues/254), [#253](https://github.com/kburson/aitm/issues/253), [#252](https://github.com/kburson/aitm/issues/252) |
| 50 | P2 | [#258](https://github.com/kburson/aitm/issues/258) [M6 V10] Qualify real-data GitHub Pages hosting and issue links | Proceed to real-data hosting and issue links after synthetic qualification and applicable M2 authorization. | [#256](https://github.com/kburson/aitm/issues/256) |
| 60 | P2 | [#257](https://github.com/kburson/aitm/issues/257) [M6 V11] Qualify timing replay and board-to-view parity | Validate timing replay and board parity after hosting and timing support. | [#258](https://github.com/kburson/aitm/issues/258), [#252](https://github.com/kburson/aitm/issues/252) |
| 65 | P2 | [#259](https://github.com/kburson/aitm/issues/259) [M6 V12] Qualify priced Cost replay and board-to-view parity | Validate priced Cost parity after hosting and qualified #230. | [#230](https://github.com/kburson/aitm/issues/230), [#258](https://github.com/kburson/aitm/issues/258), [#252](https://github.com/kburson/aitm/issues/252) |
| 70 | P2 | [#260](https://github.com/kburson/aitm/issues/260) [M6 V13] Qualify M6 release and publish the viewer tutorial | Finish release and tutorial once hosting and both parity checks pass. | [#259](https://github.com/kburson/aitm/issues/259), [#257](https://github.com/kburson/aitm/issues/257), [#258](https://github.com/kburson/aitm/issues/258) |

The board readback records open GitHub dependency edges. The accepted plans also carry
release and authorization requirements, including #72 for M6 and the M2 contracts for
hosted Viewer parity. #866 uses the completed #642 and the established #181/#457 evidence
paths. Its readback is recorded here as a GitHub-only backlog item.
