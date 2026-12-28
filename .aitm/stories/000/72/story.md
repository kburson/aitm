---
{
  "blocked-by": [
    70,
    71
  ],
  "blocking": [
    228,
    229,
    522,
    523,
    524,
    525,
    1192
  ],
  "children": [],
  "estimate": {
    "agent_hours": 2.5,
    "basis": "effort",
    "phase": "decomposition",
    "priority": "P1",
    "rationale": "story.md",
    "size": "S",
    "source": null
  },
  "expansions": [],
  "files": [
    "design/2026-12-12-72-release.md",
    "draft.md",
    "plan/2026-12-10-72-final-proof-prep.md",
    "plan/2026-12-12-72-exact-source-intake.json",
    "plan/2026-12-12-72-native-admission.json",
    "plan/2026-12-12-72-private-qualification.md",
    "plan/2026-12-12-72-release.md",
    "plan/2026-12-13-72-checks.json",
    "plan/2026-12-13-72-test.json",
    "plan/2026-12-13-72-trusted.json",
    "plan/reviews/2026-12-12-72-initial.md",
    "plan/reviews/2026-12-12-72-private-initial.md",
    "plan/reviews/2026-12-12-72-private-regrade.md",
    "plan/reviews/2026-12-12-72-regrade.md",
    "plan/reviews/2026-12-13-72-source.md",
    "retro/2026-12-13-72-delivery.md",
    "retro/2026-12-13-72-post-merge.json",
    "retro/private/benchmark-origin.json",
    "retro/private/c50-release-result.json",
    "retro/private/darwin.json",
    "retro/private/linux.json",
    "retro/private/qualification.json",
    "retro/private/reference.json"
  ],
  "id": 72,
  "issue": "https://github.com/kburson/aitm/issues/72",
  "kind": "story",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/000/2/plan/core-implementation-plan.md",
  "parent": 491,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core C60] Qualify the exact Core wheel privately",
  "trips": []
}
---

# [Core C60] Qualify the exact Core wheel privately

[Issue](https://github.com/kburson/aitm/issues/72)

## Accepted workflow reconciliation

[Core plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md) · [Native reconciliation receipt](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-26-core-native-reconciliation-receipt.json).

Current parent: [#491](https://github.com/kburson/aitm/issues/491). Key: C60. Estimate: **2.5 h**. Blocked by: #70, #71.

Retain the historical deliverable and proof where they remain applicable. Apply the parent, estimate, and dependencies in this section.

The earlier decomposition below is retained as historical provenance. Current behavior and tests follow the accepted replan.

**GitHub issue:** [kburson/aitm#72](https://github.com/kburson/aitm/issues/72) · **Parent:** [#2](../2/story.md) · **State:** Backlog.

**Separate full-file validation completed:** the core design and parent implementation plan passed separately authorized native XPR, with complete actual input retrieval verified in every round. [Plan validation](../2/plan/reviews/xpr-2026-11-09-core-plan-fullfile/review-manifest.md). The historical procedure limitation is retained in its audit and resolved by these new records. This does not establish leaf Design/Plan/JIT acceptance or implementation authority.

## User story

As a developer delivering aitm-core, I want the bounded C60 capability and proof described below so the accepted core design can be delivered with auditable dependencies and acceptance evidence.

## Scope and estimate rationale

This is the 2.5 implementation agent-hour, P1/S leaf from the [accepted parent plan](../2/plan/core-implementation-plan.md#c60-publish-and-qualify-the-exact-released-core), publication `bd4adf06c90fcf02bf0930bbdec5d477aa951740`. The estimate includes local verification and source-review engagement; it is not measured actuals or a calendar promise. S means this scoped deliverable is estimated at no more than four hours; P1 follows the core's foundational priority. Prerequisite interfaces and fixtures are reused as stated in the plan. At JIT, resplit/review if current evidence makes the cap implausible; expansion is not planned overflow.

**Blocked by:** [C53 / #70](../70/story.md), [C69 / #71](../71/story.md).

**Blocking:** none.

Dependencies include shared-file serialization, not only functional dependencies. A closed issue without delivered required interfaces is insufficient. This is an ordinary child, not an expansion. [Execution order and independent work](../2/plan/leaf-stories.md).

## Accepted decomposition excerpt

The exact current parent-plan section follows. C-keys are stable plan identities; actual issue dependencies are mapped above. This is parent decomposition evidence, not this leaf's own Design/Plan/JIT acceptance.

**Estimate:** 2.5 h · **Depends on:** C53, C69 · **Parent:** #2 · **Priority/size:** P1/S.

**Mandatory shared-file predecessors:** C53. These are included in Depends on and must be carried into the leaf issue graph.

**Touched files:** docs/release/core-m1.md; docs/release/core-m1-evidence.json.

**Consumes:** delivered contracts from the listed dependencies. **Produces:** `release-operation receipt and exact released C5 evidence manifest`. Domain request/result records live with this producer and reference the shared typed contracts above.

- [ ] **Test first:** First re-run delivered C69 checker fixtures to prove the observer before any live release. Then, only with separate release-task authority, observe/dispatch/reconcile the delivered C53 once-per-release operation for (version, delivered source, expected artifact hash). Existing conflicting artifact blocks; lost result queries exact workflow/version/provenance before retry. After publication, obtain observed-release.json and run the delivered read-only C69 checker/workflow against that exact immutable wheel. C59 runner executes the full C5 manifest on both OSes and the declared warm-laptop lane, including local-only/two-clone/repair/migration/import/budgets and containment. No source import, candidate substitution or required skip can pass C5.
- [ ] **Implement:** the named qualification/checker contract within these paths; no missing product behavior is hidden here.
- [ ] **Verify and retain:** run `uv run --package aitm-core pytest packages/aitm-core/tests/packaging/test_release_checker.py -q` to PASS plus affected contract suites and Ruff; complete source review/delivery evidence under the common cycle.

- [ ] **Post-publication verification:** run `uv run --package aitm-core pytest packages/aitm-core/tests/packaging/test_published_release.py --release-manifest <observed-release.json> -q` through the delivered read-only workflow on the named hosts, retain the complete C5 manifest/results in core-m1-evidence.json. Fixture PASS is pre-operation observer evidence only; this leaf cannot be accepted as released qualification until the post-publication PASS and all required suite reports are retained. Publication/dispatch is outside pytest; retries of the checker cannot publish.

**Risk/boundary:** Evidence-only release follow-on; no new harness implementation. Target source is delivered C53, observer source is delivered C69, and neither depends on this evidence commit. No production C6 adoption or epic closure. External waits are not implementation engagement; missing credentials/capability remains a blocker, not permission repair.

## JIT reminders and likely defects

Likely defects are the refusal, identity, timing, omission or recovery failures named in **Test first**; retain each corresponding negative assertion, not just the nominal path. Risk boundary: Evidence-only release follow-on; no new harness implementation. Target source is delivered C53, observer source is delivered C69, and neither depends on this evidence commit. No production C6 adoption or epic closure. External waits are not implementation engagement; missing credentials/capability remains a blocker, not permission repair.

Use the delivered C69 observer and C59 isolated runner against the exact released wheel. Fixture PASS alone is not released C5 acceptance.

## Bootstrap provenance

Created from accepted epic decomposition under the owner's 2026-11-09 planning assignment. GitHub issue creation occurred at `2026-11-09T08:04:35Z`; this local record was written at `2026-11-09T08:17:42Z`. Events are explicitly manual bootstrap v0 records. No unavailable core command, runtime guard, leaf review, JIT, Develop clock or implementation delivery is claimed. The original epic Refine estimate remains unchanged.

## Current decomposition reconciliation — 2026-11-09

The current accepted parent section is published `bd4adf06c90fcf02bf0930bbdec5d477aa951740`, full-plan SHA-256 `19b607f81a82ce7680339abab2adbd96ca91351c229c9bcf4dc2c0fc89d887b8`, section SHA-256 `b4aab95d2d975ccc60f6f5e92f0ec1802cb033052096ec39c391c410bd39e22b`. This record and GitHub issue keep the same permanent identity. Estimate and dependency revisions are manual bootstrap planning facts; no native reconcile/transition or runtime acceptance is asserted. [Reconciliation receipt](../2/plan/leaf-reconciliation-receipt.json).

[Design phase retrospective](../2/design/reviews/xpr-2026-11-09-core-design-fullfile/retrospective.md) and [plan phase retrospective](../2/plan/reviews/xpr-2026-11-09-core-plan-fullfile/retrospective.md) review the planning work, not this leaf's future Review→Done sign-off.

Original plan-origin metadata (retained as historical source; old events/draft remain unchanged):

```json
{
  "kind": "accepted-parent-plan",
  "story": 2,
  "key": "C60",
  "path": ".aitm/stories/000/2/plan/core-implementation-plan.md",
  "publication": "55b94bbe77a19002ff077c122560cf185652d25c",
  "raw-sha256": "2106b881d255f4547247e2ec0b9adfdfa7e51be9ec4ac12fd0cca5f05b9bf0dd",
  "section-sha256": "2aa13ab9c3838ef90ea7f847503cf2b8920a44fedb7a5c3c45886bba038cf172"
}
```

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **50** · **P1/S** · **2.5 agent-hours**. Design accepted for this manual workflow through issue #491 with scope entry **C60**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Approved EP22 performance amendment

Qualification uses the same full guarded suite manifest on every host. The 10-second gate is measured on the owner-approved eight-worker laptop fixture. [Recorded decision and scope](../../004/491/plan/2026-12-10-performance-replan-disposition.md)

[Exact landed candidate intake](plan/2026-12-12-72-exact-source-intake.json) records the version, source and wheel SHA-256 verified using the read-only workflow. A separate release authorization is required.

## Current private scope

The owner selected private qualification on December 12 and deferred public distribution. The [amended design and plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/72/plan/2026-12-12-72-private-qualification.md) supersedes all earlier public release gates for #72 and #491. Ordinary source and planning delivery continue.

## Private delivery complete

[Sign-off and agent cost](retro/2026-12-13-72-delivery.md) · [Linked PR](https://github.com/kburson/aitm/pull/1165) · [Qualification PR](https://github.com/kburson/aitm/pull/1165)

<details><summary>State history</summary>

```json
[
  {
    "capability": null,
    "label": "Backlog",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "backlog",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Refine",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "refine",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Ready for Plan",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "ready-for-plan",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Plan",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "plan",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Dev",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "dev",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Review",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "review",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Done",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "done",
    "terminal": true,
    "workflow_id": "aitm-delivery"
  }
]
```
</details>

<details><summary>Estimates</summary>

```json
{
  "decomposition": {
    "agent_hours": 2.5,
    "basis": "effort",
    "phase": "decomposition",
    "priority": "P1",
    "rationale": "story.md",
    "size": "S",
    "source": null
  }
}
```
</details>

<details><summary>Guard results</summary>

```json
[]
```
</details>

<details><summary>Expansions</summary>

```json
[]
```
</details>

<details><summary>Trips</summary>

```json
[]
```
</details>

<details><summary>Test receipts</summary>

```json
[]
```
</details>

