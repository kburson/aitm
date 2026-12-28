---
{
  "blocked-by": [
    166
  ],
  "blocking": [
    169
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 167,
  "issue": "https://github.com/kburson/aitm/issues/167",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133 T30] Bridge governed Claude operations",
  "trips": []
}
---

# [#133 T30] Bridge governed Claude operations

[Issue](https://github.com/kburson/aitm/issues/167)

[GitHub issue #167](https://github.com/kburson/aitm/issues/167) · [Parent #133](../133/story.md) · [Exact accepted plan section](https://github.com/kburson/aitm/blob/dbe0d68b3e7b977c9fbf51e26d9ae8c6f629af84/.aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md#L661)

**Required predecessors** [T29 #166](../166/story.md).

The planning estimate is 3.5 implementation agent-hours.
Recheck it at the leaf's own refinement and JIT. The parent plan
defines this leaf's boundaries. Its own applicable design, plan, JIT,
dependency proof, and implementation authority govern pickup.

## Accepted plan excerpt

### T30. Bridge governed Claude operations — 3.5h, P1, T29

**Owns** `tools/ci/tia/harness_claude.py`, `test_tia_harness_claude.py`
and the isolated Claude qualification carrier.
**Interface** `adapt_claude(event, enrollment) -> GuardRequest`.

- [ ] `test_claude_enrolled_hooks_deny_expired_lease` exercises
  pickup, resume, stop notification and governed mutations on the
  T28-qualified Claude Code surface, reusing T29's decision contract.
- [ ] Rehearse connected and disconnected Claude sessions and
  verify read-only and authorized incident actions. V(harness_claude)
  and native Claude evidence pass. Further admitted harnesses require
  separate equivalent qualification before enrollment.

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

