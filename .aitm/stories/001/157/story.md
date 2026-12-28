---
{
  "blocked-by": [
    156
  ],
  "blocking": [
    159,
    160,
    165
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 157,
  "issue": "https://github.com/kburson/aitm/issues/157",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133 T20] Authenticate workspace and incident authority",
  "trips": []
}
---

# [#133 T20] Authenticate workspace and incident authority

[Issue](https://github.com/kburson/aitm/issues/157)

[GitHub issue #157](https://github.com/kburson/aitm/issues/157) · [Parent #133](../133/story.md) · [Exact accepted plan section](https://github.com/kburson/aitm/blob/dbe0d68b3e7b977c9fbf51e26d9ae8c6f629af84/.aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md#L485)

**Required predecessors** [T19 #156](../156/story.md).

The planning estimate is 3.5 implementation agent-hours.
Recheck it at the leaf's own refinement and JIT. The parent plan
defines this leaf's boundaries. Its own applicable design, plan, JIT,
dependency proof, and implementation authority govern pickup.

## Accepted plan excerpt

### T20. Authenticate workspace and incident authority — 3.5h, P1, T19

**Owns** `tools/ci/tia/authority_io.py`, `test_tia_authority_io.py`,
and disposable host transport configuration.
**Interface** `handle(actor, request, store) -> Decision` and
`require_current_authority(repository, expected_version) -> Current | Hold`.

- [ ] `test_candidate_cannot_request_repair_or_bypass_continuity`
  checks impersonation, authorized appointment and singular repair
  binding, stale version, and unavailable or inconsistent witness.
- [ ] Qualify a restricted authenticated workspace command endpoint,
  initially SSH forced-command on the disposable host, binding
  identity and generation to credentials and operation allowlists.
  Keep workspace, health-read, candidate and merge roles separate.
  Authenticate the appointing operator and verify the appointed
  owner's exact repair binding or external-interruption diagnosis.
  Pin T18 continuity and require it on all live grants and dispatch.
  Return delivery deferral for ordinary validation against stopped
  trunk. V(authority_io) and a cross-clone request pass. Prove the
  normal entry point issues no grant and dispatches nothing with only
  T17 storage or an inconsistent witness.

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

