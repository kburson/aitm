---
schema: "aitm.story/v0"
id: 45
title: "[Core C38] Source review evidence and effective pass activation"
kind: "story"
state: done
issue: "https://github.com/kburson/aitm/issues/45"
parent: 482
children: []
blocking: [46, 49, 52, 57, 61, 63, 65, 79, 80, 506, 511]
blocked-by: [38, 42, 77, 608]
created: "2026-11-09T08:02:37Z"
updated: "2026-11-29T14:03:24.387678+00:00"
last-branch: "planning"
last-worktree: "/Users/kpburson/projects/aitm-workspace/planning"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P1"
origin: ".aitm/stories/000/2/plan/core-implementation-plan.md#c38-source-review-evidence-and-effective-pass-activation"
files: {"draft": "draft.md", "events": "events.jsonl", "design": [], "plan": ["plan/2026-11-28-planning-admission.md", "plan/2026-11-28-dev-admission.md"], "attachments": []}
expansions: []
trips: []
plan-origin: {"story": 2, "publication": "0945941c6c024b6dd621202b2456696ae1df0154", "path": ".aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md", "ledger-sha256": "0a2c7e2fba1085745032f6e2a6f4c758bda0885e728c6a40042415633d755893", "runtime-acceptance": false, "key": "C38", "parent": 482}
design-acceptance: {"mode":"owner-directed-manual-inheritance","parent":482,"design_sources":[2],"scope_entry":"C38","evidence":".aitm/stories/000/2/plan/2026-11-27-core-kickoff/refinement-readback.json"}
---

# [Core C38] Source review evidence and effective pass activation

## Accepted workflow reconciliation

[Core plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md) · [Native reconciliation receipt](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-26-core-native-reconciliation-receipt.json).

Current parent: [#482](https://github.com/kburson/aitm/issues/482). Key: C38. Estimate: **4 h**. Blocked by: #38, #42, #77.

Bind independent review and verdict to exact inputs. Retain prior findings, preserve the effective-pass clock boundary, and pass approved transformation and expected result to exact merge admission. C99 supplies positive same-target equivalence where applicable.

The earlier decomposition below is retained as historical provenance. Current behavior and tests follow the accepted replan.

**GitHub issue:** [kburson/aitm#45](https://github.com/kburson/aitm/issues/45) · **Parent:** [#2](../2/story.md) · **State:** Backlog.

**Separate full-file validation completed:** the core design and parent implementation plan passed separately authorized native XPR, with complete actual input retrieval verified in every round. [Plan validation](../2/plan/reviews/xpr-2026-11-09-core-plan-fullfile/review-manifest.md). The historical procedure limitation is retained in its audit and resolved by these new records. This does not establish leaf Design/Plan/JIT acceptance or implementation authority.

## User story

As a developer delivering aitm-core, I want the bounded C38 capability and proof described below so the accepted core design can be delivered with auditable dependencies and acceptance evidence.

## Scope and estimate rationale

This is the 3.5 implementation agent-hour, P1/S leaf from the [accepted parent plan](../2/plan/core-implementation-plan.md#c38-source-review-evidence-and-effective-pass-activation), publication `bd4adf06c90fcf02bf0930bbdec5d477aa951740`. The estimate includes local verification and source-review engagement; it is not measured actuals or a calendar promise. S means this scoped deliverable is estimated at no more than four hours; P1 follows the core's foundational priority. Prerequisite interfaces and fixtures are reused as stated in the plan. At JIT, resplit/review if current evidence makes the cap implausible; expansion is not planned overflow.

**Blocked by:** [C29 / #38](../38/story.md), [C35 / #42](../42/story.md), [C73 / #77](../77/story.md).

**Blocking:** [C39 / #46](../46/story.md), [C42 / #49](../49/story.md), [C45 / #52](../52/story.md), [C61 / #57](../57/story.md), [C62 / #63](../63/story.md), [C76 / #79](../79/story.md), [C79 / #80](../80/story.md), [C65 / #61](../61/story.md), [C49 / #65](../65/story.md).

Dependencies include shared-file serialization, not only functional dependencies. A closed issue without delivered required interfaces is insufficient. This is an ordinary child, not an expansion. [Execution order and independent work](../2/plan/leaf-stories.md).

## Accepted decomposition excerpt

The exact current parent-plan section follows. C-keys are stable plan identities; actual issue dependencies are mapped above. This is parent decomposition evidence, not this leaf's own Design/Plan/JIT acceptance.

**Estimate:** 3.5 h · **Depends on:** C29, C35, C73 · **Parent:** #2 · **Priority/size:** P1/S.

**Touched files:** src/aitm_core/reviews/source.py; src/aitm_core/reviews/activation.py; src/aitm_core/cli/review_source.py; packages/aitm-core/tests/integration/test_c38.py.

**Consumes:** delivered contracts from the listed dependencies (or no core prerequisite for C01). **Produces:** `record_source_review(evidence) -> OperationResult; reconcile_review(story, source) -> ActivationResult`. Domain request/result records live with this producer and reference the shared typed contracts above.

- [ ] **Test first:** test_effective_review: retained early pass cannot stop time until Review and all predecessor evidence apply; source changes/rework invalidate and reopen remaining clock. Provider claims require observation; declared core-only review needs retained source/session/provenance, not bare pass. Before activation, call the same C31 preflight after retained evidence ingestion and on each CAS retry. The normal review pass command with a qualifying overrun cannot activate its pass before the stop. Consume C73's validated source-review envelope rather than parsing ad hoc JSON here. Prove actual review pass cannot activate self-review, unknown identity, missing response bytes, unresolved required findings or stale source/attempt/generation; the conforming independent record stops time only at genuine eligible activation. Reuse the validated binding-history participant set and explicit current source-review policy. Any producer test here that crosses a story/defect Develop/Test/Review exit uses an explicitly composed typed StoryExitGuards fixture until C76/C79 deliver the real evaluators. An explicitly unregistered required edge must refuse as unavailable; no permissive production default. C49/C68 and C65/C66 later re-prove the relevant paths with actual C76/C79 registrations and specific guard causes.
- [ ] **Implement:** the named contract and its owned adapter within the stated paths; preserve every global constraint and failure distinction.
- [ ] **Verify and retain:** run `uv run --package aitm-core pytest packages/aitm-core/tests/integration/test_c38.py -q` to PASS plus affected contract suites and Ruff; complete source review/delivery evidence under the common cycle.

**Risk/boundary:** Activation/clock events commit together; later valid proof cannot invent earlier review stop.

## JIT reminders and likely defects

Likely defects are the refusal, identity, timing, omission or recovery failures named in **Test first**; retain each corresponding negative assertion, not just the nominal path. Risk boundary: Activation/clock events commit together; later valid proof cannot invent earlier review stop.

Pin current source and prerequisite delivery evidence before Develop. Keep the common plan verification/review/delivery cycle and exact touched-path ownership.

## Bootstrap provenance

Created from accepted epic decomposition under the owner's 2026-11-09 planning assignment. GitHub issue creation occurred at `2026-11-09T08:02:37Z`; this local record was written at `2026-11-09T08:17:42Z`. Events are explicitly manual bootstrap v0 records. No unavailable core command, runtime guard, leaf review, JIT, Develop clock or implementation delivery is claimed. The original epic Refine estimate remains unchanged.

## Current decomposition reconciliation — 2026-11-09

The current accepted parent section is published `bd4adf06c90fcf02bf0930bbdec5d477aa951740`, full-plan SHA-256 `19b607f81a82ce7680339abab2adbd96ca91351c229c9bcf4dc2c0fc89d887b8`, section SHA-256 `12d4dbad75a87a0163283b755783c5693d5fa3eacfd2ac0535f4faa89d2a2c7a`. This record and GitHub issue keep the same permanent identity. Estimate and dependency revisions are manual bootstrap planning facts; no native reconcile/transition or runtime acceptance is asserted. [Reconciliation receipt](../2/plan/leaf-reconciliation-receipt.json).

[Design phase retrospective](../2/design/reviews/xpr-2026-11-09-core-design-fullfile/retrospective.md) and [plan phase retrospective](../2/plan/reviews/xpr-2026-11-09-core-plan-fullfile/retrospective.md) review the planning work, not this leaf's future Review→Done sign-off.

Original plan-origin metadata (retained as historical source; old events/draft remain unchanged):

```json
{
  "kind": "accepted-parent-plan",
  "story": 2,
  "key": "C38",
  "path": ".aitm/stories/000/2/plan/core-implementation-plan.md",
  "publication": "55b94bbe77a19002ff077c122560cf185652d25c",
  "raw-sha256": "2106b881d255f4547247e2ec0b9adfdfa7e51be9ec4ac12fd0cca5f05b9bf0dd",
  "section-sha256": "57f88216a9ed9949299531d6a02618b1ffba87093d057ea0957452056b75ba00"
}
```

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **20** · **P1/S** · **4 agent-hours**. Design accepted for this manual workflow through issue #482 with scope entry **C38**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Reviewed EP13 amendment

[Accepted EP13 contract and proof allocation](https://github.com/kburson/aitm/blob/bffb4c403185d0c098887c263ec232866b4284dc/.aitm/stories/004/482/plan/2026-11-28-ep13-discovered-prerequisite-amendment.md).

## Delivery

[Native Linked PR #607](https://github.com/kburson/aitm/pull/607) · [Coordinator sign-off, exact receipts and Agent Cost](retro/2026-11-29-45-delivery.md).
