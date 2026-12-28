---
{
  "blocked-by": [
    70,
    1158
  ],
  "blocking": [
    72
  ],
  "children": [],
  "estimate": {
    "agent_hours": 3.0,
    "basis": "effort",
    "phase": "decomposition",
    "priority": "P1",
    "rationale": "story.md",
    "size": "S",
    "source": null
  },
  "expansions": [],
  "files": [
    "design/2026-12-12-71-core-release-checker-design.md",
    "draft.md",
    "plan/2026-12-12-71-core-release-checker-plan.md",
    "plan/2026-12-12-71-exact-trunk-candidate.json",
    "plan/2026-12-12-71-leaf-candidate.json",
    "plan/2026-12-12-71-leaf-landing.json",
    "plan/2026-12-12-71-leaf-repaired-candidate.json",
    "plan/2026-12-12-71-leaf-trusted-ci.json",
    "plan/2026-12-12-71-native-admission.json",
    "plan/2026-12-12-71-repaired-trusted-ci.json",
    "plan/2026-12-12-71-trunk-composition-preview.json",
    "plan/2026-12-12-71-trunk-trusted-ci.json",
    "plan/2026-12-12-71-verified-intake.json",
    "plan/reviews/2026-12-12-71-exact-leaf-source-review.md",
    "plan/reviews/2026-12-12-71-exact-trunk-source-review.md",
    "plan/reviews/2026-12-12-71-initial-leaf-source-review.md",
    "plan/reviews/2026-12-12-71-initial-review.md",
    "plan/reviews/2026-12-12-71-revised-review.md",
    "retro/2026-12-12-71-composed-delivery.json",
    "retro/2026-12-12-71-composed-delivery.md",
    "retro/2026-12-12-71-observed-agent-usage.json"
  ],
  "id": 71,
  "issue": "https://github.com/kburson/aitm/issues/71",
  "kind": "story",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/000/2/plan/core-implementation-plan.md",
  "parent": 491,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core C69] Read-only release checker and dual-platform workflow",
  "trips": []
}
---

# [Core C69] Read-only release checker and dual-platform workflow

[Issue](https://github.com/kburson/aitm/issues/71)

## Accepted workflow reconciliation

[Core plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md) · [Native reconciliation receipt](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-26-core-native-reconciliation-receipt.json).

Current parent: [#491](https://github.com/kburson/aitm/issues/491). Key: C69. Estimate: **3.5 h**. Blocked by: #70.

Retain the historical deliverable and proof where they remain applicable. Apply the parent, estimate, and dependencies in this section.

Integration owner. Trunk admission requires verified deliveries: #68, #69, #70.

The earlier decomposition below is retained as historical provenance. Current behavior and tests follow the accepted replan.

**GitHub issue:** [kburson/aitm#71](https://github.com/kburson/aitm/issues/71) · **Parent:** [#2](../2/story.md) · **State:** Backlog.

**Separate full-file validation completed:** the core design and parent implementation plan passed separately authorized native XPR, with complete actual input retrieval verified in every round. [Plan validation](../2/plan/reviews/xpr-2026-11-09-core-plan-fullfile/review-manifest.md). The historical procedure limitation is retained in its audit and resolved by these new records. This does not establish leaf Design/Plan/JIT acceptance or implementation authority.

## User story

As a developer delivering aitm-core, I want the bounded C69 capability and proof described below so the accepted core design can be delivered with auditable dependencies and acceptance evidence.

## Scope and estimate rationale

This is the 3 implementation agent-hour, P1/S leaf from the [accepted parent plan](../2/plan/core-implementation-plan.md#c69-read-only-release-checker-and-dual-platform-workflow), publication `bd4adf06c90fcf02bf0930bbdec5d477aa951740`. The estimate includes local verification and source-review engagement; it is not measured actuals or a calendar promise. S means this scoped deliverable is estimated at no more than four hours; P1 follows the core's foundational priority. Prerequisite interfaces and fixtures are reused as stated in the plan. At JIT, resplit/review if current evidence makes the cap implausible; expansion is not planned overflow.

**Blocked by:** [C53 / #70](../70/story.md).

**Blocking:** [C60 / #72](../72/story.md).

Dependencies include shared-file serialization, not only functional dependencies. A closed issue without delivered required interfaces is insufficient. This is an ordinary child, not an expansion. [Execution order and independent work](../2/plan/leaf-stories.md).

## Accepted decomposition excerpt

The exact current parent-plan section follows. C-keys are stable plan identities; actual issue dependencies are mapped above. This is parent decomposition evidence, not this leaf's own Design/Plan/JIT acceptance.

**Estimate:** 3 h · **Depends on:** C53 · **Parent:** #2 · **Priority/size:** P1/S.

**Touched files:** tests/packaging/release_checker.py; tests/packaging/conftest.py; tests/packaging/test_release_checker.py; tests/packaging/test_published_release.py; .github/workflows/core-post-release.yml; docs/release/core-checker.md.

**Consumes:** delivered contracts from the listed dependencies. **Produces:** `qualify_published(manifest: ReleaseManifest) -> ReleaseEvidence; pytest --release-manifest PATH option; read-only core-post-release workflow`. Domain request/result records live with this producer and reference the shared typed contracts above.

- [ ] **Test first:** test_release_checker_fixtures: success and mismatched version/hash/source, missing/uncertain artifact, omitted manifest and unsupported evidence; checker cannot publish/dispatch. conftest.py registers --release-manifest. Live test_published_release is excluded from ordinary fixture collection and must fail clearly if explicitly invoked without a manifest. The post-release workflow accepts a completed observed-release manifest and runs C59 isolated runner/full suite_manifest.json on macOS/Linux plus the declared warm-laptop budget lane; it has read-only artifact access and no publication capability. Fixture-test the workflow/option/checker and required-suite collection before source review. Missing required host/capability leaves released proof pending.
- [ ] **Implement:** the named qualification/checker contract within these paths; no missing product behavior is hidden here.
- [ ] **Verify and retain:** run `uv run --package aitm-core pytest packages/aitm-core/tests/packaging/test_release_checker.py -q` to PASS plus affected contract suites and Ruff; complete source review/delivery evidence under the common cycle.

**Risk/boundary:** Checker/workflow source must be reviewed and delivered before C60 uses it. It is test infrastructure outside the target wheel; never a pre-release assertion that a release exists.

## JIT reminders and likely defects

Likely defects are the refusal, identity, timing, omission or recovery failures named in **Test first**; retain each corresponding negative assertion, not just the nominal path. Risk boundary: Checker/workflow source must be reviewed and delivered before C60 uses it. It is test infrastructure outside the target wheel; never a pre-release assertion that a release exists.

Pin current source and prerequisite delivery evidence before Develop. Keep the common plan verification/review/delivery cycle and exact touched-path ownership.

## Bootstrap provenance

Created from accepted epic decomposition under the owner's 2026-11-09 planning assignment. GitHub issue creation occurred at `2026-11-09T08:04:31Z`; this local record was written at `2026-11-09T08:17:42Z`. Events are explicitly manual bootstrap v0 records. No unavailable core command, runtime guard, leaf review, JIT, Develop clock or implementation delivery is claimed. The original epic Refine estimate remains unchanged.

## Current decomposition reconciliation — 2026-11-09

The current accepted parent section is published `bd4adf06c90fcf02bf0930bbdec5d477aa951740`, full-plan SHA-256 `19b607f81a82ce7680339abab2adbd96ca91351c229c9bcf4dc2c0fc89d887b8`, section SHA-256 `7775cd9009a35e67d6bbce33439e8409f511313b8295c2d4c143e092b16fba60`. This record and GitHub issue keep the same permanent identity. Estimate and dependency revisions are manual bootstrap planning facts; no native reconcile/transition or runtime acceptance is asserted. [Reconciliation receipt](../2/plan/leaf-reconciliation-receipt.json).

[Design phase retrospective](../2/design/reviews/xpr-2026-11-09-core-design-fullfile/retrospective.md) and [plan phase retrospective](../2/plan/reviews/xpr-2026-11-09-core-plan-fullfile/retrospective.md) review the planning work, not this leaf's future Review→Done sign-off.

Original plan-origin metadata (retained as historical source; old events/draft remain unchanged):

```json
{
  "kind": "accepted-parent-plan",
  "story": 2,
  "key": "C69",
  "path": ".aitm/stories/000/2/plan/core-implementation-plan.md",
  "publication": "55b94bbe77a19002ff077c122560cf185652d25c",
  "raw-sha256": "2106b881d255f4547247e2ec0b9adfdfa7e51be9ec4ac12fd0cca5f05b9bf0dd",
  "section-sha256": "7775cd9009a35e67d6bbce33439e8409f511313b8295c2d4c143e092b16fba60"
}
```

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **40** · **P1/S** · **3.5 agent-hours**. Design accepted for this manual workflow through issue #491 with scope entry **C69**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Approved EP22 performance amendment

Exact source admission consumes the three sibling deliveries #68, #69 and #70. [Recorded decision and scope](../../004/491/plan/2026-12-10-approved-measured-read-gate.md)

Exact sibling source admission includes [#1158](../../011/1158/story.md) with #68, #69 and #70.

[Verified sibling intake](plan/2026-12-12-71-verified-intake.json) binds #68, #1158, #69 and #70 to their exact integration deliveries. The receipt anchors #71 planning for the read-only release checker and composed source landing.

Planning started on the exact #70 landing. [Design](design/2026-12-12-71-core-release-checker-design.md) · [Implementation plan](plan/2026-12-12-71-core-release-checker-plan.md).

Dev admitted after [independent Design and Plan acceptance](plan/reviews/2026-12-12-71-revised-review.md) and [native admission](plan/2026-12-12-71-native-admission.json).

Test checkpoint for the draft leaf PR. [Exact leaf candidate](plan/2026-12-12-71-leaf-candidate.json) binds the integration base, source head and synthetic merge tree. The trunk composition remains a distinct landing gate.

The exact leaf passed [trusted ordinary CI](plan/2026-12-12-71-leaf-trusted-ci.json). The local [trunk composition preview](plan/2026-12-12-71-trunk-composition-preview.json) preserves both README and external-call policy changes and passes local fixture and guard checks. The hosted installed-wheel matrix and final source reviews govern delivery.

The [first exact source review](plan/reviews/2026-12-12-71-initial-leaf-source-review.md) found missing controller binding at each publisher job. Two regression cases reproduced the problem. Both pass on the [replacement leaf candidate](plan/2026-12-12-71-leaf-repaired-candidate.json), which is back in Test for a fresh hosted run and source re-grade.

The replacement leaf passed [independent exact source re-grade](plan/reviews/2026-12-12-71-exact-leaf-source-review.md) and [trusted ordinary CI](plan/2026-12-12-71-repaired-trusted-ci.json). The Linux and macOS installed-wheel lane remains the merge gate.

[Leaf PR #1164 landed](plan/2026-12-12-71-leaf-landing.json) with its exact accepted review and hosted evidence. Draft [trunk PR #1140](https://github.com/kburson/aitm/pull/1140) now contains the reviewed siblings, the #71 leaf, and the exact current trunk composition. [Composed candidate receipt](plan/2026-12-12-71-exact-trunk-candidate.json).

The composed candidate passed [independent exact-source review](plan/reviews/2026-12-12-71-exact-trunk-source-review.md), [trusted ordinary CI](plan/2026-12-12-71-trunk-trusted-ci.json), and the [protected integration and coverage gate](https://github.com/kburson/aitm/actions/runs/49048197609). The exact installed-wheel matrix remains the final CI gate for #1140.

[Exact composed trunk delivery and #72 handoff](retro/2026-12-12-71-composed-delivery.md). The original leaf PR and final trunk PR are both recorded.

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
    "agent_hours": 3.0,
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

