---
{
  "blocked-by": [
    159,
    160
  ],
  "blocking": [
    162
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 161,
  "issue": "https://github.com/kburson/aitm/issues/161",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133 T24] Validate repair on a broken base",
  "trips": []
}
---

# [#133 T24] Validate repair on a broken base

[Issue](https://github.com/kburson/aitm/issues/161)

[GitHub issue #161](https://github.com/kburson/aitm/issues/161) · [Parent #133](../133/story.md) · [Exact accepted plan section](https://github.com/kburson/aitm/blob/dbe0d68b3e7b977c9fbf51e26d9ae8c6f629af84/.aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md#L566)

**Required predecessors** [T22 #159](../159/story.md), [T23 #160](../160/story.md).

The planning estimate is 4 implementation agent-hours.
Recheck it at the leaf's own refinement and JIT. The parent plan
defines this leaf's boundaries. Its own applicable design, plan, JIT,
dependency proof, and implementation authority govern pickup.

## Accepted plan excerpt

### T24. Validate repair on a broken base — 4h, P1, T22/T23

**Owns** `tools/ci/tia/repair.py`, `.github/workflows/tia-repair.yml`,
`test_tia_repair.py`.
**Interface** `verify_repair(candidate, incident, reference) -> FullProof`.

- [ ] `test_broken_base_setup_and_full_candidate` pins the base
  failure, records reference inventory at its actual revision,
  and refuses a selected-only or partial two-failure repair.
- [ ] Run an independently qualified trusted full candidate route
  when base controls cannot run, using T23's qualified route and
  T10's ordered reference dispositions. Permit only incident-accounted
  base-side gaps, preserve candidate floors and independent
  disposition for gate changes. V(repair) and the isolated broken
  lock/setup case pass.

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

