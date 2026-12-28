---
{
  "blocked-by": [
    165
  ],
  "blocking": [
    167
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 166,
  "issue": "https://github.com/kburson/aitm/issues/166",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133 T29] Bridge governed Codex operations",
  "trips": []
}
---

# [#133 T29] Bridge governed Codex operations

[Issue](https://github.com/kburson/aitm/issues/166)

[GitHub issue #166](https://github.com/kburson/aitm/issues/166) · [Parent #133](../133/story.md) · [Exact accepted plan section](https://github.com/kburson/aitm/blob/dbe0d68b3e7b977c9fbf51e26d9ae8c6f629af84/.aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md#L647)

**Required predecessors** [T28 #165](../165/story.md).

The planning estimate is 4 implementation agent-hours.
Recheck it at the leaf's own refinement and JIT. The parent plan
defines this leaf's boundaries. Its own applicable design, plan, JIT,
dependency proof, and implementation authority govern pickup.

## Accepted plan excerpt

### T29. Bridge governed Codex operations — 4h, P1, T28

**Owns** `tools/ci/tia/harness.py`, `test_tia_harness.py`, and the
isolated Codex qualification carrier.
**Interface** `guard(request, authority_client) -> Permit | Hold`.

- [ ] `test_running_agent_loses_authority_before_notification` and
  `test_read_only_and_incident_roles` cover pickup, resume and
  bounded mutation. Preserve local changes and locks.
- [ ] Wire the T28-qualified Codex Desktop entry points and trusted
  stop-notification path to the authenticated enrollment. Prove a
  connected stop, missed notification, and fresh denial on
  disconnected mutation. V(harness) plus native Codex evidence pass.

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

