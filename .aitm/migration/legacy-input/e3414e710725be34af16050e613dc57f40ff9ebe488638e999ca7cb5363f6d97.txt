---
schema: "aitm.story/v0"
id: 242
title: "[Core C89] Installed managed PR and evidence commands"
kind: "story"
state: done
issue: "https://github.com/kburson/aitm/issues/242"
linked-pr: "https://github.com/kburson/aitm/pull/1135"
parent: 490
children: []
blocking: [513, 514, 1136]
blocked-by: [240, 241, 499]
created: "2026-11-11T15:58:21Z"
updated: "2026-12-10T09:35:06Z"
last-branch: "planning"
estimate: {"agent-hours": 3.5, "size": "S"}
priority: "P1"
origin: ".aitm/stories/000/2/plan/2026-11-11-2-governed-pr-lifecycle-reconciliation.md#c89"
files: {"draft":null,"events":"events.jsonl","design":[],"plan":["plan/2026-12-10-jit.md","plan/2026-12-10-jit-acceptance.json","plan/reviews/2026-12-10-jit-review.md","plan/reviews/2026-12-10-jit-initial-findings.md","plan/pr-1135-test-candidate.json","plan/2026-12-10-test-admission.md","plan/pr-1135-initial-verifier.json","plan/pr-1135-initial-core.json","plan/reviews/pr-1135-initial-source-acceptance.md","plan/reviews/pr-1135-initial-source-acceptance.json","plan/pr-1135-initial-reviewed-verifier.json"],"attachments":["attachments/timing/ep21-clock.json"]}
expansions: []
trips: []
plan-origin: {"story": 2, "publication": "0945941c6c024b6dd621202b2456696ae1df0154", "path": ".aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md", "ledger-sha256": "0a2c7e2fba1085745032f6e2a6f4c758bda0885e728c6a40042415633d755893", "runtime-acceptance": false, "key": "C89", "parent": 490}
design-acceptance: {"mode":"owner-directed-manual-inheritance","parent":490,"design_sources":[2],"scope_entry":"C89","evidence":".aitm/stories/000/2/plan/2026-11-27-core-kickoff/refinement-readback.json"}
---

# [Core C89] Installed managed PR and evidence commands

## Accepted workflow reconciliation

[Core plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md) · [Native reconciliation receipt](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-26-core-native-reconciliation-receipt.json).

Current parent: [#490](https://github.com/kburson/aitm/issues/490). Key: C89. Estimate: **3.5 h**. Blocked by: #240, #241, #499.

Register composed source for Dev, mount pickup and governed PR operations through the shared catalog, and require local proof before push and current hosted CI/XPR for merge. Retirement happens after verified closeout under its retained dependent fence. C100/C101 prove the mounted order and parity.

The earlier decomposition below is retained as historical provenance. Current behavior and tests follow the accepted replan.

[GitHub issue #242](https://github.com/kburson/aitm/issues/242) · [Parent #2](../../000/2/story.md) · Backlog.

## Scope

Thin installed command handlers and a catalog/dispatch contract for aitm-github and aitm-harness.

**Estimate** 3 implementation agent-hours, P1/S, including fixture verification and independent source review. Recheck the four-hour bound at leaf JIT.

**Blocked by** [C87 / #240](../240/story.md), [C88 / #241](../241/story.md).

**Blocking** none.

**Owned areas** src/aitm_core/cli/managed_pr.py; packages/aitm-core/tests/integration/test_c89.py.

## Acceptance criteria

- [ ] Through the installed entrypoint, invoke authorized push/refresh, ready/retarget, merge and scoped PR, review and CI evidence reads through the same Core dispatcher. Compare help, catalog, typed results and denied routes. Keep unavailable host operations visible as unavailable. Skill/MCP parity and real hosted controls are the receiving packages' fixtures.
- [ ] Run the named Core test module and affected contracts, then retain exact review and delivery evidence under the leaf's applicable plan.

[Accepted parent amendment](../../000/2/plan/2026-11-11-2-governed-pr-and-branch-lifecycle.md) · [Child reconciliation](../../000/2/plan/2026-11-11-2-governed-pr-lifecycle-reconciliation.md#c89).

The leaf's own applicable Design, Plan, JIT and pickup authority are separate.

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **20** · **P1/S** · **3.5 agent-hours**. Design accepted for this manual workflow through issue #490 with scope entry **C89**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Verified delivery

Signed by the Codex delivery coordinator at `2026-12-10T09:24:33Z`. [PR #1135](https://github.com/kburson/aitm/pull/1135) landed on `codex/490-integration` at `13d7b4dcb1e04c3f6d3523d4d127c1fa63d1200e`. The ordered parents and result tree match the independently accepted candidate. All 109 selected Core qualification nodes passed in authenticated CI. [Hosted Core proof](plan/pr-1135-initial-core.json) · [Independent source acceptance](plan/reviews/pr-1135-initial-source-acceptance.md) · [Reviewed verifier](plan/pr-1135-initial-reviewed-verifier.json)

C89 installs eight governed PR and evidence commands through the existing Core dispatcher. The mounted test exercised the scoped operational gates, separate source and target refresh, exact original merge recovery without duplicate sends, and retained structured Review findings while comment projection was pending.

## Actual clock time

Partial Actual of 840.806 measured agent-seconds (0.23355722 hours). Measured activity covers the attributable planning and implementation intervals through the exact source cutoff. Explicit passive mailbox waits, independent review duration, hosted CI, and unallocated coordinator time are outside measured Actual. [Timing evidence](attachments/timing/ep21-clock.json)

## Agent Cost

| Attributed work | Cached input tokens | New input tokens | Output tokens | Provider-reported cost | Billed cost |
| --- | ---: | ---: | ---: | --- | --- |
| Codex C89 boundary inventory | 2,140,928 | 20,159 | 3,657 | Unknown | Unknown |
| Codex C89 JIT draft | 2,638,976 | 19,310 | 4,456 | Unknown | Unknown |
| Codex C89 JIT refinement | 1,950,848 | 7,064 | 3,051 | Unknown | Unknown |
| Codex C89 plan feasibility | 2,409,984 | 11,674 | 1,080 | Unknown | Unknown |
| Codex C89 implementation | 12,863,488 | 32,358 | 21,715 | Unknown | Unknown |
| Grok 4.7 initial JIT findings | 161,152 | 93,699 | 8,023 | $0.10747808 | Unknown |
| Grok 4.7 independent JIT | 634,112 | 127,970 | 12,967 | $0.22127132 | Unknown |
| Grok 4.7 exact source acceptance | 1,505,664 | 94,728 | 14,862 | $0.35069640 | Unknown |
| Shared integration and closeout | Unknown | Unknown | Unknown | Unknown | Unknown |

Provider totals reflect the retained review receipts. Verified billed amounts are unknown.
