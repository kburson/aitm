---
{
  "blocked-by": [
    95
  ],
  "blocking": [],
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
    "attachments/activation-summary.md",
    "attachments/claude-startup-diagnostic.md",
    "attachments/desktop-marker-diagnostic.md",
    "design/design.md",
    "draft.md",
    "plan/claude-startup-recovery-jit.md",
    "plan/claude-startup-recovery-review.md",
    "plan/desktop-marker-recovery-jit.md",
    "plan/desktop-marker-recovery-review.md",
    "plan/implementation-plan.md",
    "plan/jit.md",
    "plan/pickup-review.md",
    "retro/2026-11-09-implementer-retrospective.md",
    "retro/2026-11-09-late-retrospective.md"
  ],
  "id": 96,
  "issue": "https://github.com/kburson/aitm/issues/96",
  "kind": "story",
  "origin": ".aitm/stories/000/83/plan/usage-capture-implementation-plan.md",
  "parent": 83,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Usage U11] Project Mac activation and dogfood proof",
  "trips": []
}
---

# [Usage U11] Project Mac activation and dogfood proof

[Issue](https://github.com/kburson/aitm/issues/96)

[GitHub issue](https://github.com/kburson/aitm/issues/96) · [Parent #83](../83/story.md) · Done

**Required predecessors** [#95](../95/story.md)

## Accepted parent decomposition

**Files** `README.md` and the sanitized receipt at `.aitm/stories/000/83/attachments/activation-receipt.json` on planning. U10 supplies the installed qualification command and tests.

- [ ] After execution and activation are authorized, use scheduled Core #2 child preparation for C01/#3 and C02/#4 as the normal shared-chat observation where separately authorized. Use one controlled real Codex planning session with an epic and two draft children to supply any missing hydration, focused planning or graduation evidence. Use disposable scoped identities for graduation in that proof and label them controlled. Run an overlapping normal Claude review. The validator distinguishes these live sources from fixture-only evidence. The time spent on observed planning and review is outside U11’s 3.5-hour qualification estimate. If neither route produces sufficient evidence, retain the gap and keep the C01 checkpoint open.
- [ ] Build the two rehearsal environments from the reviewed wheel and a version-only rehearsal wheel of the same reviewed source, each with a recorded digest. Rehearse upgrade and rollback in isolated project state before installing the production collector.
- [ ] Install the reviewed package on the project Mac. Observe unattended launchd startup, verify restart catch-up, rehearse supported backup and upgrade with verified recovery and same-cutoff parity, exercise the real routes including supported nested work, model/effort changes and retry evidence or explicit coverage gaps, and validate and publish the receipt with the version, dated evidence and digest. Demonstrate an export replay without duplication and that Unknown remains visible.
- [ ] Verify that the collector is active and coverage is current before authorizing C01 pickup. The same service and ledger continue when Core is released and when C44 starts accepting compatible usage.

## Accepted amendment

[Revised implementation plan](../83/plan/usage-capture-replan.md). Include up to 0.5 agent-hour total for the short dedicated controlled Codex and Claude qualification workload below. The prior 3.5 hours cover installation, recovery rehearsal, receipt verification and reporting.

## Current pickup

[Design](design/design.md) · [Plan](plan/implementation-plan.md) · [JIT](plan/jit.md) · [Scoped review](plan/pickup-review.md). This is a manual Develop admission for the dedicated worktree at the pinned base.

[Accepted Desktop carrier amendment](../83/plan/usage-capture-desktop-marker-replan.md). [Recovery JIT](plan/desktop-marker-recovery-jit.md) and [independent pickup review](plan/desktop-marker-recovery-review.md) resume live qualification on the exact protected #98 release.

[Live isolated Desktop marker diagnostic](attachments/desktop-marker-diagnostic.md).

[Live Claude startup diagnostic](attachments/claude-startup-diagnostic.md). Return to Planning pending the reviewed scanner amendment and exact protected release. Production activation remains pending.

[Claude startup recovery JIT](plan/claude-startup-recovery-jit.md) and [independent review](plan/claude-startup-recovery-review.md). Resume live qualification on the exact protected PR #99 release.

Protected source and project Mac activation verified. [Qualified activation receipt](../83/attachments/activation-receipt.json) SHA-256 `9ec31a4f320a6a36eed2bde0970697444db5bdf6cff4eefbef80c75a7b4d5062`. The production service and ledger remain active.

[Project Mac activation summary](attachments/activation-summary.md).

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

