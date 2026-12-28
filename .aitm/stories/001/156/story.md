---
{
  "blocked-by": [
    155
  ],
  "blocking": [
    157
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 156,
  "issue": "https://github.com/kburson/aitm/issues/156",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133 T19] Connect trusted scheduled evidence and freshness",
  "trips": []
}
---

# [#133 T19] Connect trusted scheduled evidence and freshness

[Issue](https://github.com/kburson/aitm/issues/156)

[GitHub issue #156](https://github.com/kburson/aitm/issues/156) · [Parent #133](../133/story.md) · [Exact accepted plan section](https://github.com/kburson/aitm/blob/dbe0d68b3e7b977c9fbf51e26d9ae8c6f629af84/.aitm/stories/001/133/plan/test-impact-analysis-implementation-plan.md#L469)

**Required predecessors** [T18 #155](../155/story.md).

The planning estimate is 3 implementation agent-hours.
Recheck it at the leaf's own refinement and JIT. The parent plan
defines this leaf's boundaries. Its own applicable design, plan, JIT,
dependency proof, and implementation authority govern pickup.

## Accepted plan excerpt

### T19. Connect trusted scheduled evidence and freshness — 3h, P1, T18

**Owns** `tools/ci/tia/health_ingress.py`,
`test_tia_health_ingress.py`, and the disposable host's evidence
read identity. **Interface**
`refresh_host_evidence(expected, provider, now) -> HealthEvent`.

- [ ] `test_read_identity_and_missed_dispatch_hold` rejects candidate
  ingestion and records missed schedule under a scoped read-only
  hosting API identity. Refuse replay, wrong workflow or revision,
  and expired evidence.
- [ ] On the trusted host, run the independent freshness check and
  feed only T15's verified facts to the continuity-bound authority.
  V(health_ingress) and the isolated delayed/missing dispatch proof
  pass without granting merge or workspace credentials.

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

