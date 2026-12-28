---
{
  "blocked-by": [
    85
  ],
  "blocking": [
    88,
    89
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
    "plan/claude-sideband-jit.md",
    "plan/claude-sideband-pickup-review.md",
    "plan/claude-sideband-repair.md",
    "plan/claude-sideband-source-review.md",
    "plan/claude-startup-jit.md",
    "plan/claude-startup-pickup-review.md",
    "plan/claude-startup-source-review.md",
    "plan/implementation-plan.md",
    "plan/jit.md",
    "plan/pickup-review.md",
    "plan/source-review.md",
    "retro/2026-11-09-implementer-retrospective.md",
    "retro/2026-11-09-late-retrospective.md"
  ],
  "id": 87,
  "issue": "https://github.com/kburson/aitm/issues/87",
  "kind": "story",
  "origin": ".aitm/stories/000/83/plan/usage-capture-implementation-plan.md",
  "parent": 83,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Usage U03] Eligible source cursor and activation boundary",
  "trips": []
}
---

# [Usage U03] Eligible source cursor and activation boundary

[Issue](https://github.com/kburson/aitm/issues/87)

[GitHub issue](https://github.com/kburson/aitm/issues/87) · [Parent #83](../83/story.md) · Done

**Required predecessors** [#85](../85/story.md)

## Accepted parent decomposition

**Files** `src/aitm_usage/sources/{__init__,scan}.py`, `tests/test_scan.py`.

**Contract** `discover(registration: Registration) -> Iterator[CandidateSource]` and `scan(source: CandidateSource, checkpoint: SourceCheckpoint | None, cutoff: datetime) -> FrameBatch`. Return sanitized source-boundary evidence from approved-root candidates so U02 can verify enrollment before any usage admission. Resolve project eligibility per segment using configured checkout/worktree anchors or a validated explicit enrollment from U02. Keep readable unbound segments excluded. Separate physical incarnation from verified logical stream. Use keyed source locators and anchors and rediscover under approved roots. Check root confinement before opening and after replacement detection. Keep raw paths transient and record observed client/format versions. Read complete JSONL rows only. Publish cursor and observations through U01.

- [ ] Write `test_activation_cutoff_and_archive_continuity` with pre-cutoff, delayed first scan, partial final row, verified archive copy, overlap without continuity, replacement mid-read and symlink escape. Assert that one logical stream resumes once, unverifiable overlap is quarantined, and diagnostics include neither raw path, cwd, branch nor malformed payload. An unsupported format, unfamiliar usage shape, and recognized turn activity without recognized usage report gaps independently of the heartbeat. Include an explicitly enrolled reviewer outside the checkout under an approved root, an unbound session under that root and a later unrelated segment from the same session. Verify only enrolled project evidence enters the ledger.
- [ ] Run `test_scan.py` to show failure, implement discovery, cutoff and cursor handling, then pass leaf verification.

## Current pickup

[Design](design/design.md) · [Plan](plan/implementation-plan.md) · [JIT](plan/jit.md) · [Scoped review](plan/pickup-review.md). This is a manual Develop admission for the dedicated worktree at the pinned base.

[Source verification and independent review](plan/source-review.md). Staged for the reviewed #83 integration. Delivery evidence is recorded when the package lands.

## Supplemental scanner pickup

The [native Claude metadata plan](plan/claude-sideband-repair.md) passed scoped independent review at raw SHA-256 `8df8dc435006f4520defef5f5b255cb7df136ca0b8a544f1460735bcc952e2d8`. The review verified that untimed metadata cannot change eligibility, cutoff or watermarks. The original reviewed scanner remains staged while #88 finishes. Reopen the scanner in its owned worktree on the exact subsequent integration base before #89 starts.

[Supplemental JIT](plan/claude-sideband-jit.md) · [Independent pickup review](plan/claude-sideband-pickup-review.md). The original source receipt remains part of the story history.

[Supplemental exact source verification and independent acceptance](plan/claude-sideband-source-review.md).

[Claude startup scanner JIT](plan/claude-startup-jit.md) · [Independent pickup review](plan/claude-startup-pickup-review.md). Earlier source acceptance remains retained.

[Claude startup exact independent source review](plan/claude-startup-source-review.md). Earlier source reviews remain retained.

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

