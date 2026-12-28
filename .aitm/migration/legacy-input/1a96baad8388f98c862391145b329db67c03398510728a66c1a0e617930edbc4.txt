---
schema: "aitm.story/v0"
id: 78
title: "[Core C77] Legacy kind normalization and unresolved inventory"
kind: "story"
state: done
linked-pr: "https://github.com/kburson/aitm/pull/1074"
issue: "https://github.com/kburson/aitm/issues/78"
parent: 486
children: []
blocking: [53]
blocked-by: [5, 6]
created: "2026-11-09T13:42:09Z"
updated: "2026-12-09T00:14:49Z"
last-branch: "planning"
last-worktree: "/Users/kpburson/projects/aitm-workspace/planning"
estimate: {"agent-hours": 2.5, "size": "S"}
priority: "P1"
origin: ".aitm/stories/000/2/plan/core-implementation-plan.md#c77-legacy-kind-normalization-and-unresolved-inventory"
plan-origin: {"story": 2, "publication": "0945941c6c024b6dd621202b2456696ae1df0154", "path": ".aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md", "ledger-sha256": "0a2c7e2fba1085745032f6e2a6f4c758bda0885e728c6a40042415633d755893", "runtime-acceptance": false, "key": "C77", "parent": 486}
files: {"draft": "draft.md", "events": "events.jsonl", "design": [], "plan": ["plan/2026-12-08-c77.md", "plan/2026-12-08-planning-admission.json", "plan/2026-12-08-dev-admission.md", "plan/2026-12-08-dev-admission.json", "plan/reviews/2026-12-08-c77-jit-round-4.md", "plan/2026-12-08-test-admission.json", "plan/2026-12-08-review-admission.json", "plan/2026-12-08-pr-1074-hosted.json", "plan/2026-12-08-pr-1074-verifier-review.json"], "attachments": []}
expansions: []
trips: []
design-acceptance: {"mode":"owner-directed-manual-inheritance","parent":486,"design_sources":[2],"scope_entry":"C77","evidence":".aitm/stories/000/2/plan/2026-11-27-core-kickoff/refinement-readback.json"}
---

# [Core C77] Legacy kind normalization and unresolved inventory

## Accepted workflow reconciliation

[Core plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md) · [Native reconciliation receipt](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-26-core-native-reconciliation-receipt.json).

Current parent: [#486](https://github.com/kburson/aitm/issues/486). Key: C77. Estimate: **2.5 h**. Blocked by: #5, #6.

Retain the historical deliverable and proof where they remain applicable. Apply the parent, estimate, and dependencies in this section.

The earlier decomposition below is retained as historical provenance. Current behavior and tests follow the accepted replan.

**GitHub issue:** [kburson/aitm#78](https://github.com/kburson/aitm/issues/78) · **Parent:** [#2](../2/story.md) · **State:** Backlog.

**Separate full-file validation completed:** the core design and parent implementation plan passed separately authorized native XPR, with complete actual input retrieval verified in every round. [Plan validation](../2/plan/reviews/xpr-2026-11-09-core-plan-fullfile/review-manifest.md). The historical procedure limitation is retained in its audit and resolved by these new records. This does not establish leaf Design/Plan/JIT acceptance or implementation authority.

## User story

As a developer delivering aitm-core, I want the bounded C77 capability and proof below so the accepted core design can be delivered with auditable dependencies and acceptance evidence.

## Scope and estimate rationale

This is a 2.5 implementation agent-hour, P1/S leaf from the [accepted parent plan](../2/plan/core-implementation-plan.md#c77-legacy-kind-normalization-and-unresolved-inventory). S is the bounded ≤4 h scope; P1 follows the foundational core priority. The estimate includes local verification and source review, reuses delivered prerequisite contracts, and is not measured actuals or a calendar promise. Resplit/review at JIT if the cap is not defensible; expansion is not planned overflow.

**Blocked by:** [C03 / #5](../5/story.md), [C54 / #6](../6/story.md).

**Blocking:** [C46 / #53](../53/story.md).

Dependencies include shared-file serialization. Required interfaces and evidence must actually be delivered; a closed issue alone is insufficient. This is an ordinary child, not an expansion. [Execution order and independent work](../2/plan/leaf-stories.md).

## Accepted decomposition excerpt

This exact parent section is input to the leaf's later own Design/Plan/JIT, not an acceptance of those documents.

**Estimate:** 2.5 h · **Depends on:** C03, C54 · **Parent:** #2 · **Priority/size:** P1/S.

**Touched files:** src/aitm_core/models/migration_kind.py; src/aitm_core/migration/kinds.py; packages/aitm-core/tests/unit/test_c77.py.

**Consumes:** delivered contracts from the listed dependencies. **Produces:** `map_legacy_kind(header, existing_facts, source_provenance) -> KindMapping`. Domain records live with this producer and reuse the existing typed evidence/guard contracts.

- [ ] **Test first:** test_legacy_kind_mapping maps explicit legacy kind to the normalized initial graduation/kind fact, retaining header path and raw digest. Table vectors cover story/defect/spike/epic; #1/#2 sample headers remain epic. Missing, unknown or contradictory header/fact kinds produce unresolved required inventory, never a story default. No historical split is synthesized. This pure helper owns only kind resolution; C46 supplies pinned actual header bytes/provenance and integrates its unresolved entries, C48 blocks apply, and C51 proves actual whole-corpus folds. The model/result is reused by C46 rather than redefining MigrationInventory.
- [ ] **Implement:** the named bounded contract and production adapter within these paths; no hidden later wiring.
- [ ] **Verify and retain:** run `uv run --package aitm-core pytest packages/aitm-core/tests/unit/test_c77.py -q` to PASS plus affected contract suites and Ruff; complete source review/delivery evidence under the common cycle.

**Risk/boundary:** Pure in-memory vectors only; no Git/process/network in this unit lane. Retain the distinction between authoritative historical facts and header-derived backfill.

## JIT reminders and likely defects

Retain every negative assertion under Test first; these identify likely failure cases, not just the nominal path. Risk boundary: Pure in-memory vectors only; no Git/process/network in this unit lane. Retain the distinction between authoritative historical facts and header-derived backfill.

Pin current source/prerequisite deliveries before Develop, follow the common plan verification/source-review/delivery cycle and preserve exact touched-path ownership.

## Bootstrap provenance

Created from accepted epic decomposition under the owner's scoped planning authority. GitHub issue creation: `2026-11-09T13:42:09Z`; local bootstrap record: `2026-11-09T13:53:09Z`. No unavailable core command, leaf acceptance, runtime guard, JIT, implementation clock or delivery is claimed. The initial epic Refine estimate remains unchanged.

## Current decomposition reconciliation — 2026-11-09

The current accepted parent section is published `bd4adf06c90fcf02bf0930bbdec5d477aa951740`, full-plan SHA-256 `19b607f81a82ce7680339abab2adbd96ca91351c229c9bcf4dc2c0fc89d887b8`, section SHA-256 `35eb268529173fb55c14fc63e78ad3206c3e738367554c25f2fc8712d42ffab5`. This record and GitHub issue keep the same permanent identity. Estimate and dependency revisions are manual bootstrap planning facts; no native reconcile/transition or runtime acceptance is asserted. [Reconciliation receipt](../2/plan/leaf-reconciliation-receipt.json).

[Design phase retrospective](../2/design/reviews/xpr-2026-11-09-core-design-fullfile/retrospective.md) and [plan phase retrospective](../2/plan/reviews/xpr-2026-11-09-core-plan-fullfile/retrospective.md) review the planning work, not this leaf's future Review→Done sign-off.

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **10** · **P1/S** · **2.5 agent-hours**. Design accepted for this manual workflow through issue #486 with scope entry **C77**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).
