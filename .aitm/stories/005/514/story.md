---
{
  "blocked-by": [
    81,
    242,
    499,
    513
  ],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/ep21-clock.json",
    "draft.md",
    "plan/2026-12-10-jit-acceptance.json",
    "plan/2026-12-10-jit.md",
    "plan/2026-12-10-pivot-evidence-acceptance.json",
    "plan/2026-12-10-pivot-evidence.md",
    "plan/pr-1139-initial-core.json",
    "plan/pr-1139-initial-local-verification.json",
    "plan/pr-1139-initial-reviewed-verifier.json",
    "plan/pr-1139-initial-verifier.json",
    "plan/reviews/2026-12-10-jit-review.md",
    "plan/reviews/2026-12-10-pivot-evidence-review.md",
    "plan/reviews/pr-1139-initial-source-acceptance.json",
    "plan/reviews/pr-1139-initial-source-acceptance.md",
    "retro/ep21-closed-readback.json",
    "retro/ep21-delivery.md",
    "retro/ep21-trunk-landing.json",
    "retro/ep21-verified-landing.json"
  ],
  "id": 514,
  "issue": "https://github.com/kburson/aitm/issues/514",
  "kind": "story",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/005/514/events.jsonl#L1",
  "parent": 490,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core C101] CLI/MCP parity and hosted restart refusals",
  "trips": []
}
---

# [Core C101] CLI/MCP parity and hosted restart refusals

[Issue](https://github.com/kburson/aitm/issues/514)

**GitHub issue:** [#514](https://github.com/kburson/aitm/issues/514)

## Current scope and parent

Parent: #490. Core coordination: #2. State: Ready for Planning.

`tests/integration/test_c101.py` · installed CLI/MCP parity and restart scenarios. Use identical versioned operations, refuse direct managed effects on the qualified route, and replay interrupted post-merge closeout while refusing trip demotion, pivot, and abandon. Real host proof remains with M2/M3.

**Integration owner.** Prepare the authorized slice resource if applicable. Require exact sibling deliveries #240, #242, #1136, #513, slice proof, and the applicable trunk gates before landing. The sibling-delivery set gates merge and is separate from native code prerequisites.

**Estimate:** 4 implementation agent-hours including verification and review. **Blocked by:** #81, #242, #499, #513.

[Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md). The parent plan does not establish this child’s Design, Plan, JIT applicability, or implementation authority.

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **40** · **P1/S** · **4 agent-hours**. Design accepted for this manual workflow through issue #490 with scope entry **C101**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Verified delivery

Signed by the Codex delivery coordinator at `2026-12-10T12:55:57Z`. [PR #1139](https://github.com/kburson/aitm/pull/1139) landed on `codex/490-integration` at `33e707870d3f416d3346166ea70860704cafaca6`. The ordered parents and result tree match the independently accepted candidate. All 169 selected Core qualification nodes passed in authenticated CI. [Hosted Core proof](plan/pr-1139-initial-core.json) · [Independent source acceptance](plan/reviews/pr-1139-initial-source-acceptance.md) · [Reviewed verifier](plan/pr-1139-initial-reviewed-verifier.json)

The pristine installed CLI and fixture MCP replayed the same retained hosted merge, with one dispatch, exact verified-delivery refusals, and a single authored closeout after a lost planning acknowledgement. The exact leaf is part of the reviewed trunk landing at `e7fd060643959d3f86a1784ee579731e20e9ddfd`. [Aggregate PR #1133](https://github.com/kburson/aitm/pull/1133) · [Passing trunk push CI](https://github.com/kburson/aitm/actions/runs/48550129827)

## Actual clock time

Partial Actual of 1,951.052 measured agent-seconds (0.54195889 hours). Measured activity covers attributable fixture study, implementation and active local checks. Parallel agents each contribute observed active time once. Passive local waits, hosted CI, independent review duration and unallocated coordination are excluded. [Timing evidence](attachments/timing/ep21-clock.json)

## Agent Cost

| Attributed work | Cached input tokens | New input tokens | Output tokens | Provider-reported cost | Billed cost |
| --- | ---: | ---: | ---: | --- | --- |
| Codex installed C101 workflow witness, durable recovery and active verification | 37,060,480 | 83,654 | 48,782 | Unknown | Unknown |
| Codex test-only MCP protocol discovery | 898,176 | 19,259 | 2,132 | Unknown | Unknown |
| Codex installed MCP adapter and isolated validation | 1,522,816 | 16,572 | 6,563 | Unknown | Unknown |
| Codex test planning Git acknowledgement fault study | 3,455,104 | 19,332 | 3,755 | Unknown | Unknown |
| Codex exact shared closeout acknowledgement fault and verification | 2,622,976 | 12,964 | 6,518 | Unknown | Unknown |
| Grok 4.7 initial JIT findings | 1,925,760 | 128,572 | 17,660 | $0.45083456 | Unknown |
| Grok 4.7 independent JIT | 1,699,584 | 93,268 | 16,674 | $0.38636648 | Unknown |
| Grok 4.7 exact source acceptance | 2,944,128 | 101,921 | 19,875 | $0.61035304 | Unknown |
| Grok 4.7 C101 JIT revision 2 | 1,605,504 | 283,654 | 17,850 | $0.50223440 | Unknown |
| Grok 4.7 C101 JIT revision 3 | 1,521,408 | 214,346 | 15,679 | $0.43637980 | Unknown |
| Grok 4.7 C101 interrupted pivot review | 823,040 | 68,293 | 7,334 | $0.20131740 | Unknown |
| Grok 4.7 C101 pivot review initial findings | 905,344 | 151,124 | 10,639 | $0.27837636 | Unknown |
| Grok 4.7 C101 pivot review follow-up | 538,496 | 91,330 | 8,714 | $0.17142528 | Unknown |
| Grok 4.7 C101 pivot policy evidence finding | 970,624 | 69,717 | 9,140 | $0.23105924 | Unknown |
| Grok 4.7 C101 expand route finding | 2,036,864 | 88,513 | 13,303 | $0.43359384 | Unknown |
| Grok 4.7 C101 pivot evidence clarification | 888,192 | 113,732 | 10,809 | $0.25038076 | Unknown |
| Shared integration and closeout | Unknown | Unknown | Unknown | Unknown | Unknown |

Provider totals reflect the retained review receipts. Verified billed amounts are unknown.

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

