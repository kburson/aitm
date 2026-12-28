---
{
  "blocked-by": [
    142,
    162
  ],
  "blocking": [
    168
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 163,
  "issue": "https://github.com/kburson/aitm/issues/163",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133 T26] Bind incident probes to the repaired revision",
  "trips": []
}
---

# [#133 T26] Bind incident probes to the repaired revision

[Issue](https://github.com/kburson/aitm/issues/163)

[GitHub issue #163](https://github.com/kburson/aitm/issues/163) · [Parent #133](../133/story.md) · [Exact accepted plan section](https://github.com/kburson/aitm/blob/dbe0d68b3e7b977c9fbf51e26d9ae8c6f629af84/.aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md#L596)

**Required predecessors** [T05 #142](../142/story.md), [T25 #162](../162/story.md).

The planning estimate is 3 implementation agent-hours.
Recheck it at the leaf's own refinement and JIT. The parent plan
defines this leaf's boundaries. Its own applicable design, plan, JIT,
dependency proof, and implementation authority govern pickup.

## Accepted plan excerpt

### T26. Bind incident probes to the repaired revision — 3h, P1, T05/T25

**Owns** `tools/ci/tia/incident_probe.py`, `test_tia_incident_probe.py`.
**Interface** `bind_probe(incident, full_proof, approved_policy) -> IncidentProbe`.

- [ ] `test_probe_includes_all_failures_and_fences_version_change`
  rejects a stale, unsigned or client-chosen probe. Bind approval,
  current incident/version, exact repaired trunk and every verified
  failing test ID. An unresolved or missing required probe holds.
- [ ] For each challenged effective workspace, union the incident
  probe with selection over relevant local changes and conflict
  resolutions. Use trustworthy full fallback on uncertainty.
  V(incident_probe) passes for a local change that restores the bug.
  T31 and T32 consume only current authority-bound probes.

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

