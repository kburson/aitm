---
{
  "blocked-by": [],
  "blocking": [],
  "children": [
    104,
    105,
    106
  ],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/2026-11-11-103-pr-244-rerun-verifier-delivery.md",
    "attachments/2026-11-11-103-pr-246-three-worker-delivery.md",
    "attachments/2026-11-15-103-parallel-base-post-cutover.md",
    "attachments/delivery-evidence.md",
    "attachments/local-coverage-baseline.md",
    "design/github-ci-quality-gates-design.md",
    "design/reviews/sar-2026-11-09-ci-design/review-manifest.md",
    "design/reviews/spr-2026-11-09-ci-design/review-manifest.md",
    "design/reviews/spr-2026-11-09-ci-design/reviewer-response-1.md",
    "design/reviews/spr-2026-11-09-ci-design/reviewer-response-2.md",
    "design/reviews/spr-2026-11-09-ci-design/reviewer-response-3.md",
    "design/reviews/spr-2026-11-09-ci-design/reviewer-response-4.md",
    "design/reviews/xpr-2026-11-09-ci-design/native/review-2001d40a8de8ac60b2d33b424e958263-author-response-1.md",
    "design/reviews/xpr-2026-11-09-ci-design/native/review-2001d40a8de8ac60b2d33b424e958263-author-response-2.md",
    "design/reviews/xpr-2026-11-09-ci-design/native/review-2001d40a8de8ac60b2d33b424e958263-review-manifest.md",
    "design/reviews/xpr-2026-11-09-ci-design/native/review-2001d40a8de8ac60b2d33b424e958263-reviewer-response-1.md",
    "design/reviews/xpr-2026-11-09-ci-design/native/review-2001d40a8de8ac60b2d33b424e958263-reviewer-response-2.md",
    "design/reviews/xpr-2026-11-09-ci-design/native/review-2001d40a8de8ac60b2d33b424e958263-reviewer-response-3.md",
    "design/reviews/xpr-2026-11-09-ci-design/patch-000.diff",
    "design/reviews/xpr-2026-11-09-ci-design/patch-001.diff",
    "design/reviews/xpr-2026-11-09-ci-design/patch-002.diff",
    "design/reviews/xpr-2026-11-09-ci-design/patch-003.diff",
    "design/reviews/xpr-2026-11-09-ci-design/retrieval-audit.md",
    "design/reviews/xpr-2026-11-09-ci-design/review-instructions.md",
    "design/reviews/xpr-2026-11-09-ci-design/review-manifest.md",
    "plan/2026-11-11-103-three-worker-python-delivery.md",
    "plan/implementation-plan.md",
    "plan/reviews/sar-2026-11-09-ci-plan/review-manifest.md",
    "plan/reviews/spr-2026-11-09-ci-plan/review-manifest.md",
    "plan/reviews/spr-2026-11-09-ci-plan/reviewer-response-1.md",
    "plan/reviews/spr-2026-11-09-ci-plan/reviewer-response-2.md",
    "plan/reviews/spr-2026-11-09-ci-plan/reviewer-response-3.md",
    "plan/reviews/spr-2026-11-09-ci-plan/reviewer-response-4.md",
    "plan/reviews/spr-2026-11-09-ci-plan/reviewer-response-5.md",
    "plan/reviews/xpr-2026-11-09-ci-plan/native/review-44f64007335423b619630c9411253753-author-response-1.md",
    "plan/reviews/xpr-2026-11-09-ci-plan/native/review-44f64007335423b619630c9411253753-author-response-2.md",
    "plan/reviews/xpr-2026-11-09-ci-plan/native/review-44f64007335423b619630c9411253753-review-manifest.md",
    "plan/reviews/xpr-2026-11-09-ci-plan/native/review-44f64007335423b619630c9411253753-reviewer-response-1.md",
    "plan/reviews/xpr-2026-11-09-ci-plan/native/review-44f64007335423b619630c9411253753-reviewer-response-2.md",
    "plan/reviews/xpr-2026-11-09-ci-plan/native/review-44f64007335423b619630c9411253753-reviewer-response-3.md",
    "plan/reviews/xpr-2026-11-09-ci-plan/patch-000.diff",
    "plan/reviews/xpr-2026-11-09-ci-plan/patch-001.diff",
    "plan/reviews/xpr-2026-11-09-ci-plan/patch-002.diff",
    "plan/reviews/xpr-2026-11-09-ci-plan/patch-003.diff",
    "plan/reviews/xpr-2026-11-09-ci-plan/retrieval-audit.md",
    "plan/reviews/xpr-2026-11-09-ci-plan/review-instructions.md",
    "plan/reviews/xpr-2026-11-09-ci-plan/review-manifest.md",
    "plan/three-worker-python-hosted-queue.json",
    "retro/2026-11-10-ci-epic.md"
  ],
  "id": 103,
  "issue": "https://github.com/kburson/aitm/issues/103",
  "kind": "epic",
  "origin": ".aitm/manual-delivery-checklist.md",
  "parent": null,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "GitHub CI and repository quality gates",
  "trips": []
}
---

# GitHub CI and repository quality gates

[Issue](https://github.com/kburson/aitm/issues/103)

[GitHub issue #103](https://github.com/kburson/aitm/issues/103)

As an AITM contributor, I want reproducible checks on each source story PR so exact test evidence, independent review and prompt verified closure are possible.

[Reviewed design](design/github-ci-quality-gates-design.md) proposes GitHub Actions for the current Python package, lint and validation for Markdown, JSON and YAML, and a TypeScript lane when a package exists. The owner set a 90% product coverage floor and values behavioral tests. The design starts with full applicable tests and preserves coverage as execution is parallelized.

Standalone infrastructure work. [Manual delivery checklist](../../../manual-delivery-checklist.md).

Design accepted on exact SHA-256 `d48fc2bd0b1973c48a39b4b197a9ab7e97d77db7bdd34980e58022037d4c1ed0` after [SAR](design/reviews/sar-2026-11-09-ci-design/review-manifest.md), [independent manual SPR](design/reviews/spr-2026-11-09-ci-design/review-manifest.md), and [native Claude XPR](design/reviews/xpr-2026-11-09-ci-design/review-manifest.md).

Refined as a **10.0-agent-hour P1 epic** with three independent leaves. Each leaf stays within four implementation agent-hours and closes on its own evidence. The local baseline was **530 passing tests and 90.9551% line coverage**. Hosted evidence remains a delivery gate. [Baseline](attachments/local-coverage-baseline.md).

[Implementation plan](plan/implementation-plan.md) accepted at exact SHA-256 `f81b4d18c36b1294c4bfc0635cf8bba67f231250a6a398dd92ddda63adb465fb` after [SAR](plan/reviews/sar-2026-11-09-ci-plan/review-manifest.md), [independent manual SPR](plan/reviews/spr-2026-11-09-ci-plan/review-manifest.md), [native Claude XPR](plan/reviews/xpr-2026-11-09-ci-plan/review-manifest.md). #103 stayed in Planning during those reviews. The leaves are [#104](../104/story.md), [#105](../105/story.md), and [#106](../106/story.md), in dependency order.

**Historical binding blocker.** #104 returned to Planning after the [live GitHub binding probe](../104/attachments/github-binding-probe-attempt-1.md). GitHub associated the run with the PR head and the observed metadata did not independently bind it to the exact synthetic merge. The bootstrap PR was held as a draft while that evidence was missing. The [reviewed ordinary PR binding amendment](../104/design/github-tested-merge-binding-replan.md) preserves the normal story PR and adds signed GitHub Actions identity evidence. A fresh JIT, separate execution authorization and a successful live proof still gate delivery. The original failure evidence remains historical.

The [#104 signing probe](../104/attachments/github-signing-probe-result.md) passed and closed the binding feasibility question for this route. Production CI and delivery remain separate gates.

The [#104 local delivery checkpoint](../104/attachments/local-delivery-checkpoint.md) records passing local verification and the remaining production authority gates. [#105](../105/story.md) and [#106](../106/story.md) have reviewed design and plan artifacts. Their predecessor gates remain open.

Full-Auto delivery resumed on November 10. The owner authorized recurring public attestations with the reviewed permissions and sanitized digests and metadata, and authorized #104 to enter Develop before the first CI result. Passing CI and independent review are evidence for this epic's acceptance.

All three children are Done and closed. The local and hosted CI build passed and its exact final signed result was independently verified. [Delivery evidence](attachments/delivery-evidence.md) · [Post-cutover verification](attachments/2026-11-15-103-parallel-base-post-cutover.md) · [Signed epic retrospective](retro/2026-11-10-ci-epic.md).

The last gate was the signed epic retrospective at `2026-11-10T08:10:47-0600`. GitHub recorded Completed closure at `2026-11-10T14:10:47Z` and the Project item was read back as Done.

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
{}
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

