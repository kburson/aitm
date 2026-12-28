---
{
  "blocked-by": [
    153
  ],
  "blocking": [
    155,
    164
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 154,
  "issue": "https://github.com/kburson/aitm/issues/154",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133 T17] Persist authority and merge intents",
  "trips": []
}
---

# [#133 T17] Persist authority and merge intents

[Issue](https://github.com/kburson/aitm/issues/154)

[GitHub issue #154](https://github.com/kburson/aitm/issues/154) · [Parent #133](../133/story.md) · [Exact accepted plan section](https://github.com/kburson/aitm/blob/dbe0d68b3e7b977c9fbf51e26d9ae8c6f629af84/.aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md#L432)

**Required predecessors** [T16 #153](../153/story.md).

The planning estimate is 3.5 implementation agent-hours.
Recheck it at the leaf's own refinement and JIT. The parent plan
defines this leaf's boundaries. Its own applicable design, plan, JIT,
dependency proof, and implementation authority govern pickup.

## Accepted plan excerpt

### T17. Persist authority and merge intents — 3.5h, P1, T16

**Owns** `tools/ci/tia/authority_store.py`, `test_tia_authority_store.py`.
**Interface** `apply(expected_version, operation) -> Decision` and
`get_pending(repository) -> Intent | None`.

- [ ] `test_stale_version_and_crash_hold_pending_intent` races two
  writes and restarts between intent reservation and reconciliation.
- [ ] Use one protected SQLite store on the trusted host and durable
  compare-and-swap updates. Deduplicate authenticated event IDs.
  Persist pending host mutation and its exact authorization before
  dispatch, with no ordinary retry during uncertain state. Deliver
  T17 as a closed storage seam with fixture-only state transitions.
  The store exposes facts and intents, with no live Healthy or
  authority issuance. T18 adds continuity verification before any
  live admission. Missing, restored or inconsistent state stays held.
  V(authority_store) passes without discarding locks or evidence.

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

