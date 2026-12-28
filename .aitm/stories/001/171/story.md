---
{
  "blocked-by": [
    151
  ],
  "blocking": [
    172,
    173,
    174
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 171,
  "issue": "https://github.com/kburson/aitm/issues/171",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133 T34] Implement selected-mode gate in shadow",
  "trips": []
}
---

# [#133 T34] Implement selected-mode gate in shadow

[Issue](https://github.com/kburson/aitm/issues/171)

[GitHub issue #171](https://github.com/kburson/aitm/issues/171) · [Parent #133](../133/story.md) · [Exact accepted plan section](https://github.com/kburson/aitm/blob/dbe0d68b3e7b977c9fbf51e26d9ae8c6f629af84/.aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md#L729)

**Required predecessors** [T14 #151](../151/story.md).

The planning estimate is 4 implementation agent-hours.
Recheck it at the leaf's own refinement and JIT. The parent plan
defines this leaf's boundaries. Its own applicable design, plan, JIT,
dependency proof, and implementation authority govern pickup.

## Accepted plan excerpt

### T34. Implement selected-mode gate in shadow — 4h, P1, T14

**Owns** `tools/ci/tia/selected_gate.py`, `test_tia_selected_gate.py`,
and the selected-only advisory job in `.github/workflows/tia-shadow.yml`.
**Interface** `evaluate_selected(plan, candidate, exact_base) -> GateReport`.

- [ ] `test_full_exact_base_and_changed_line_floor` checks 89.5%
  fails, 90% passes, executable deletion with zero denominator
  chooses full, and unobserved runtime outcomes remain unknown.
- [ ] Apply proposed complete inventories and selected runtime
  comparison with full exact-base evidence; keep mandated helpers,
  child/wheel/file checks. A measured deficit fails, unverifiable
  scope chooses full if trustworthy, and a failed test blocks.
  Run an actual selected and a forced-fallback candidate in the
  read-only hosted shadow, with compatible trusted exact-base proof.
  V(selected_gate) and the hosted receipts pass without publishing
  required PR authority.

## Superseded scope hold

Keep this original scope on hold under the [reviewed #133 fallback](https://github.com/kburson/aitm/blob/62b2c5f5af388a1b889c8440d91bc89a365effbd/.aitm/stories/001/133/plan/2026-11-12-133-ci-warning-manual-recovery-replan.md). The native dependencies remain historical.

## Replaced scope

On 2026-11-16 the owner replaced this unfinished scope. The record and any evidence stay. [Replacement](../133/plan/2026-11-16-133-pr-feedback-replacement.md).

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

