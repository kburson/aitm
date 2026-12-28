---
{
  "blocked-by": [
    84
  ],
  "blocking": [
    86,
    87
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
    "plan/pickup-review.md",
    "plan/source-review.md",
    "retro/2026-11-09-implementer-retrospective.md",
    "retro/2026-11-09-late-retrospective.md"
  ],
  "id": 85,
  "issue": "https://github.com/kburson/aitm/issues/85",
  "kind": "story",
  "origin": ".aitm/stories/000/83/plan/usage-capture-implementation-plan.md",
  "parent": 83,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Usage U02] Scope inbox and provider-session binding",
  "trips": []
}
---

# [Usage U02] Scope inbox and provider-session binding

[Issue](https://github.com/kburson/aitm/issues/85)

[GitHub issue](https://github.com/kburson/aitm/issues/85) · [Parent #83](../83/story.md) · Done

**Required predecessors** [#84](../84/story.md)

## Accepted parent decomposition

**Files** `src/aitm_usage/{scopes,cli}.py`, `tests/test_scopes.py`.

**Contract** `enqueue_marker(directory: Path, marker: ScopeMarker) -> MarkerId`, `resolve_scope(observation: Observation, view: LedgerView) -> ScopeResolution`, and `attest_marker(marker: ScopeMarker, boundary: SourceBoundary) -> MarkerDisposition`. The private inbox uses atomic file publication. Require a monotonic per-session scope sequence and proof the marker was published before its effective request or turn boundary. Validate against the SourceBoundary contract using fixtures in this leaf. A boundary may be proven for a candidate session under an approved source root before that session is enrolled. Candidate evidence carries no usage into the ledger. Admission covers only the explicit eligible segment after a proven marker. U04 and U05 provide real boundaries and U08 connects them. A late scan can resolve an already-published marker. A marker created after a claimed boundary can affect only a later verifiable boundary, and an explicit correction appends a revision. Return pending until the enrolled adapter validates the boundary, then commit the marker and return an accepted receipt. A supported serial request marker precedes the first child response in provider order. A turn-only marker is emitted before the child turn begins. Enrollment binds the explicit owner provider session and generation. A same-story marked reviewer keeps its own role and an unproven session is unassigned. Consume into the ledger before acknowledging. Expose scope mark, development bind and scope correct through the queued CLI operations in the command table.

**Normal session proof.** For Codex Desktop, derive the session reference from the invoking agent's `CODEX_THREAD_ID` and confirm it against the enrolled rollout's session metadata. A same-turn marker is admissible when a recognized in-session tool call and result carry its opaque command receipt in provider order before the next recorded model request boundary. Otherwise use a pre-turn marker with the next verifiable turn ID. For Claude Code, the controlled launcher reserves a session UUID with `--session-id` before work and verifies the emitted init or transcript session identity. An authorized resume uses the already enrolled session. For a native review launched by a broker, use its verified reviewer launch/join identity and bind the first provable boundary after enrollment. Setup work before that remains Unknown. A source-proven serialized tool receipt or a marker recorded before the next turn provides order. Timestamps on their own do not prove order. Keep unverifiable session or boundary claims pending or Unknown. Do not retain raw tool content.

- [ ] Write `test_planning_scope_and_development_owner` with one epic and two children in a single session. Verify first child request and switch-back for marker-first and observation-first arrival, Unknown while unresolved, scope before the next turn when the request boundary cannot be proven, owner-only development default, unmarked nonowner, compatible marked reviewer, conflicting marker quarantine, housekeeping and two review roles. Exercise actual CLI marker publication, idempotent inbox replay, recorded correction that preserves an earlier as-of result, invalid retroactive claim and duplicate sequence.
- [ ] Run `test_scopes.py` to show failure, implement the marker and rollup contract, then pass leaf verification.

## Accepted amendment

[Revised implementation plan](../83/plan/usage-capture-replan.md). Own the typed development binding, scope correction and shared inbox command identity, digest and disposition. Put durable envelopes in types.py. Wire exact admission and replay in ledger.py only where needed to make consumption and disposition atomic. Write consumption and its disposition in the same ledger transaction. A replay returns the current recorded disposition. Pending may advance to final once. Final dispositions are immutable and conflicting bytes never overwrite either. Verify these transitions and ignore unpublished temporary files.

## Current pickup

[Design](design/design.md) · [Plan](plan/implementation-plan.md) · [JIT](plan/jit.md) · [Scoped review](plan/pickup-review.md). This is a manual Develop admission for the dedicated worktree at the pinned base.

[Source verification and independent review](plan/source-review.md). Staged for the reviewed #83 integration. Delivery evidence is recorded when the package lands.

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

