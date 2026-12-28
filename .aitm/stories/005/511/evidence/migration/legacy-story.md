---
schema: "aitm.story/v0"
id: 511
title: "[Core C99] Target-tip CI refresh and review equivalence"
kind: "story"
state: done
linked-pr: "https://github.com/kburson/aitm/pull/1129"
issue: "https://github.com/kburson/aitm/issues/511"
parent: 489
children: []
blocking: [241, 513]
blocked-by: [45, 77, 233]
created: "2026-11-27T04:49:15Z"
updated: "2026-12-10T06:15:48Z"
last-branch: "planning"
last-worktree: "/Users/kpburson/projects/aitm-workspace/planning"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P1"
origin: ".aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md"
plan-origin: {"story": 2, "publication": "0945941c6c024b6dd621202b2456696ae1df0154", "path": ".aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md", "ledger-sha256": "0a2c7e2fba1085745032f6e2a6f4c758bda0885e728c6a40042415633d755893", "runtime-acceptance": false, "key": "C99"}
files: {"draft":"draft.md","events":"events.jsonl","design":[],"plan":["plan/2026-12-09-jit.md","plan/2026-12-09-jit-acceptance.json","plan/reviews/2026-12-09-jit-review.md","plan/2026-12-09-test-candidate.json","plan/pr-1129-initial-verifier.json","plan/pr-1129-initial-core.json"],"attachments":["attachments/timing/2026-12-10-provider-clock.json"]}
expansions: []
trips: []
design-acceptance: {"mode":"owner-directed-manual-inheritance","parent":489,"design_sources":[2],"scope_entry":"C99","evidence":".aitm/stories/000/2/plan/2026-11-27-core-kickoff/refinement-readback.json"}
---

# [Core C99] Target-tip CI refresh and review equivalence

**GitHub issue:** [#511](https://github.com/kburson/aitm/issues/511)

## Current scope and parent

Parent: #489. Core coordination: #2. State: Ready for Planning.

`src/aitm_core/verification/review_equivalence.py` · `compare_review_scope(previous, candidate) -> EquivalenceResult`. `tests/integration/test_c99.py` proves a same-target advance may retain review on positive exact reviewed inputs and diff equivalence only, requires new CI, and records old admission invalidation. Source or target changes require fresh XPR.

**Estimate:** 4 implementation agent-hours including verification and review. **Blocked by:** #45, #77, #233.

[Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md). The parent plan does not establish this child’s Design, Plan, JIT applicability, or implementation authority.

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **30** · **P1/S** · **4 agent-hours**. Design accepted for this manual workflow through issue #489 with scope entry **C99**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Verified delivery

[Linked PR #1129](https://github.com/kburson/aitm/pull/1129) landed the independently accepted C99 tree on the EP20 integration branch. [Implementer sign-off](retro/2026-12-10-511-implementer-retrospective.md) · [Agent Cost](retro/2026-12-10-511-agent-cost.md) · [Verified landing](retro/pr-1129-verified-landing.json) · [GitHub closure and Project Done readback](retro/2026-12-10-511-closeout-readback.json).
