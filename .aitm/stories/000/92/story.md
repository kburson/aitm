---
{
  "blocked-by": [
    91
  ],
  "blocking": [
    93
  ],
  "children": [],
  "estimate": {
    "agent_hours": 3.5,
    "basis": "effort",
    "phase": "decomposition",
    "priority": "P1",
    "rationale": null,
    "size": "S",
    "source": null
  },
  "expansions": [],
  "files": [
    "design/design.md",
    "draft.md",
    "plan/implementation-plan.md",
    "plan/jit.md",
    "plan/launch-health-jit.md",
    "plan/launch-health-pickup-review.md",
    "plan/launch-health-source-review.md",
    "plan/pickup-review.md",
    "plan/source-review.md",
    "retro/2026-11-09-implementer-retrospective.md",
    "retro/2026-11-09-late-retrospective.md"
  ],
  "id": 92,
  "issue": "https://github.com/kburson/aitm/issues/92",
  "kind": "story",
  "origin": ".aitm/stories/000/83/plan/usage-capture-implementation-plan.md",
  "parent": 83,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Usage U08] Collector service, live commands and status",
  "trips": []
}
---

# [Usage U08] Collector service, live commands and status

[Issue](https://github.com/kburson/aitm/issues/92)

[GitHub issue](https://github.com/kburson/aitm/issues/92) · [Parent #83](../83/story.md) · Done

**Required predecessors** [#91](../91/story.md)

## Accepted parent decomposition

**Files** `src/aitm_usage/{service,cli}.py`, `tests/test_service.py`.

**Contract** `collect_once(registration: Registration, ledger: Ledger) -> CollectionReport` and `run_service(registration: Registration, interval_seconds: int = 15) -> int`. Wire actual providers, cursors, inbox and heartbeat in the same process. An explicit register command pins approved roots, permitted checkout/worktree anchors, and the activation cut-off before scanning. Apply U06 accounting to each committed adapter batch and expose U02 task and feature rollups with tokens, known price and Unknown coverage. A restart reloads the registration without resetting the cut-off. `status --json` reports version, heartbeat, interpreter version, per-source watermarks, observed-through time, lag, known retention limits and coverage. Poll local sources without model calls. Restart from durable state.

- [ ] Write `test_service_commands_and_coverage` through the actual service entry point with temporary project roots and both providers. Verify the command table, confirmed registration, `collect-once` lease refusal, and that a bind, correction and anchor addition are queued and acknowledged while the same service keeps its writer lock. Test permission loss, incomplete rows, and separate heartbeat, watermarks and source lag. Verify known price reaches direct and inclusive rollups, Unknown price preserves tokens, and quota and spend remain separate.
- [ ] Run `test_service.py` to show failure, implement the loop and commands, then pass leaf verification.

## Accepted amendment

[Revised implementation plan](../83/plan/usage-capture-replan.md). Extend types.py with typed registration and source anchor records and their static codecs. Edit only the source-anchor dispatch case in scopes.py. Keep approved raw roots in private configuration and store only pseudonymous anchor records and configuration identity in the ledger. Prove restart and acknowledgment of an added anchor without resetting the activation boundary.

## Current pickup

[Design](design/design.md) · [Plan](plan/implementation-plan.md) · [JIT](plan/jit.md) · [Scoped review](plan/pickup-review.md). This is a manual Develop admission for the dedicated worktree at the pinned base.

[Source verification and independent review](plan/source-review.md). Staged for the reviewed #83 integration. Delivery evidence is recorded when the package lands.

[Launch health supplemental JIT](plan/launch-health-jit.md) · [Independent pickup review](plan/launch-health-pickup-review.md). The original collector source receipt is preserved.

[Launch health supplemental source acceptance](plan/launch-health-source-review.md). Original collector review and real process proof retained.

Protected source and project Mac activation verified. [Qualified activation receipt](../83/attachments/activation-receipt.json) SHA-256 `9ec31a4f320a6a36eed2bde0970697444db5bdf6cff4eefbef80c75a7b4d5062`. The production service and ledger remain active.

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
{
  "decomposition": {
    "agent_hours": 3.5,
    "basis": "effort",
    "phase": "decomposition",
    "priority": "P1",
    "rationale": null,
    "size": "S",
    "source": null
  }
}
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

