---
{
  "blocked-by": [
    139
  ],
  "blocking": [
    145,
    146
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/2026-11-11-144-trusted-pytest-observation-refusal.md",
    "attachments/timing/133-native-progress-20261116-144.json",
    "design/2026-11-11-144-trusted-pytest-observation-design.md",
    "design/reviews/spr-2026-11-11-wave30-design/2026-11-11-144-design-refinement-author-disposition.md",
    "design/reviews/spr-2026-11-11-wave30-design/2026-11-11-144-design-refinement-final-review.md",
    "design/reviews/spr-2026-11-11-wave30-design/2026-11-11-144-design-refinement-review.md",
    "design/reviews/spr-2026-11-11-wave30-design/design-revision.diff",
    "design/reviews/spr-2026-11-11-wave30-design/refinement-revision.diff",
    "design/reviews/spr-2026-11-11-wave30-design/review-manifest.md",
    "plan/2026-11-11-144-refinement-draft.md",
    "plan/2026-11-11-144-refinement.md",
    "plan/2026-11-11-144-refusal-delivery-plan.md",
    "plan/2026-11-11-144-refusal-documentary-validation.md",
    "plan/2026-11-11-144-refusal-jit.md",
    "plan/2026-11-12-144-terminal-refusal.md",
    "plan/closure-receipt.json",
    "plan/reviews/2026-11-11-144-refusal-report-review.md",
    "plan/reviews/spr-2026-11-11-wave30-jit/2026-11-11-144-refusal-plan-jit-review.md",
    "plan/reviews/spr-2026-11-11-wave30-jit/review-manifest.md",
    "retro/2026-11-11-144-implementer-refusal-signoff.md"
  ],
  "id": 144,
  "issue": "https://github.com/kburson/aitm/issues/144",
  "kind": "spike",
  "origin": ".aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133 T07] Qualify trusted pytest observation",
  "trips": []
}
---

# [#133 T07] Qualify trusted pytest observation

[Issue](https://github.com/kburson/aitm/issues/144)

[GitHub issue #144](https://github.com/kburson/aitm/issues/144) · [Parent #133](../133/story.md) · [Exact accepted plan section](https://github.com/kburson/aitm/blob/dbe0d68b3e7b977c9fbf51e26d9ae8c6f629af84/.aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md#L268)

**Required predecessors** [T02 #139](../139/story.md).

The planning estimate is 3.5 implementation agent-hours.
Recheck it at the leaf's own refinement and JIT. The parent plan
defines this leaf's boundaries. Its own applicable design, plan, JIT,
dependency proof, and implementation authority govern pickup.

## Accepted plan excerpt

### T07. Qualify trusted pytest observation — 3.5h, P1, T02

**Owns** spike report and disposable fixtures, with no production
observer. **Interface** a pinned host/runner capability receipt,
attack cases, and a bounded controller design or an explicit refusal.

- [ ] In an isolated qualified macOS/APFS runner, distinguish
  candidate-writable output from an externally observed runner.
  Exercise forged same-shape receipt, removed test during collection,
  fake pass through in-process hooks, and authenticated failure with
  a missing sibling shard. Include native child-process coverage.
- [ ] Prototype an independently controlled observer and receipt
  channel under a separate principal. Qualify complete collection
  before assignment and actual execution afterward. In particular,
  hide a newly collected ID before assignment and substitute a pass
  after assignment. Require a trusted completeness check or refusal
  in both full and selected modes. Document what arbitrary
  candidate code in a pytest process can still influence. Passing
  fixture output or artifact provenance alone cannot prove actual
  test execution. If the boundary cannot resist the cases, stop
  T08/T09 and their descendants. Keep #103 and local advisory available
  and return the boundary to design review.

## Wave 3 refinement draft

Rank 30. The required predecessors are Closed as completed and marked Done. [Refinement draft](plan/2026-11-11-144-refinement-draft.md).

## Wave 30 leaf design and refinement

- [Design](design/2026-11-11-144-trusted-pytest-observation-design.md) · SHA-256 `04489f58b31a1904e9e6f0926a6ed9a9e2c00f4362f55d95343863cc1240a8cc`
- [Refinement](plan/2026-11-11-144-refinement.md) · SHA-256 `0eccbc15c939aba16526993429bf6b3b1937ece8988430f4ed9ee489587e615d`
- [Independent review](design/reviews/spr-2026-11-11-wave30-design/review-manifest.md)

## Wave 30 Plan and JIT

- [Plan](plan/2026-11-11-144-refusal-delivery-plan.md) · SHA-256 `d74f55051d3f006ac08f4b548f9b2a07e3556370271fc2e06543ba73692cbd5c`
- [Jit](plan/2026-11-11-144-refusal-jit.md) · SHA-256 `4015a1d91882e2052d771bd8a9ca6d155880d2e679e481874f9fd3a8dffd0999`
- [Independent review](plan/reviews/spr-2026-11-11-wave30-jit/review-manifest.md)

## Wave 30 prerequisite refusal

[Refusal](attachments/2026-11-11-144-trusted-pytest-observation-refusal.md) · [Documentary validation](plan/2026-11-11-144-refusal-documentary-validation.md) · [Independent acceptance](plan/reviews/2026-11-11-144-refusal-report-review.md).

All six trial cases remain unrun. Both modes remain unqualified. The initial Wave 30 disposition held #144 open pending verified authorization and independent observation capability.

### Implementer sign-off

[Signed retrospective](retro/2026-11-11-144-implementer-refusal-signoff.md) records verified archival delivery of the refusal and Unknown active implementation time.

## Owner-directed terminal refusal

[Closure disposition](plan/2026-11-12-144-terminal-refusal.md) supersedes the earlier open-issue instruction for this attempt and preserves the capability hold on #145 and #146.

### Verified closure

[Closure receipt](plan/closure-receipt.json) records GitHub Closed as not planned, Project Done / Discarded, and the continuing qualification hold on #145 and #146.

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

