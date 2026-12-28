---
{
  "blocked-by": [
    169
  ],
  "blocking": [
    173,
    174,
    176
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 170,
  "issue": "https://github.com/kburson/aitm/issues/170",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133 T33] Enforce current workspace proof on live admission",
  "trips": []
}
---

# [#133 T33] Enforce current workspace proof on live admission

[Issue](https://github.com/kburson/aitm/issues/170)

[GitHub issue #170](https://github.com/kburson/aitm/issues/170) · [Parent #133](../133/story.md) · [Exact accepted plan section](https://github.com/kburson/aitm/blob/dbe0d68b3e7b977c9fbf51e26d9ae8c6f629af84/.aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md#L713)

**Required predecessors** [T32 #169](../169/story.md).

The planning estimate is 3.5 implementation agent-hours.
Recheck it at the leaf's own refinement and JIT. The parent plan
defines this leaf's boundaries. Its own applicable design, plan, JIT,
dependency proof, and implementation authority govern pickup.

## Accepted plan excerpt

### T33. Enforce current workspace proof on live admission — 3.5h, P1, T32

**Owns** the workspace admission composition in
`tools/ci/tia/authority_io.py`, the T29/T30 native entry-point adapters'
admission wiring, and `test_tia_live_admission.py`.
**Interface** `admit_live(request, continuity, fix_observer) -> Lease | Denial`.

- [ ] `test_live_entry_denies_store_only_or_stale_workspace` proves
  the real lease entry point requires T20 continuity, then T32's
  fresh applicable proof, then T27's operation policy.
- [ ] Run an ordinary native mutation after a valid acknowledgment
  followed by a reverted effective state. Refuse the mutation.
  Refuse a newly enrolled or reopened workspace with stale base and
  admit the same operation only after its fix proof verifies.
  V(live_admission) and the enrolled native smoke pass.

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

