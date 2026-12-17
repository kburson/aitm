---
schema: "aitm.story/v0"
id: 1237
title: "[Core] Require verified delivery housekeeping on entry to Done"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1237"
parent: 1
children: []
blocking: []
created: "2026-12-17T20:03:43Z"
updated: "2026-12-17T20:04:15.981Z"
estimate: {"agent-hours": 6, "size": "L", "scope": "implementation"}
priority: "P1"
origin: ".aitm/stories/011/1199/plan/housekeeping.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: []
last-branch: "planning"
---

# [Core] Require verified delivery housekeeping on entry to Done

## Outcome

As a delivery owner, I need Core to refuse Done until the required closeout records are present and verified. A completed issue should be ready for delivery review without a manual audit.

Parent #1 · P1 · Rank 280 · L · Preliminary estimate 6 implementation agent-hours. Ready for refinement. Prioritize before the next delivery wave because every closeout can encounter this gap. No new dependency on #523 or hosting.

## Incident

#1199 and all twelve children reached Closed and Done with empty Project 24 Actual, Actual coverage and Linked pull requests fields. The manual checklist and issue text contained PR URLs. Neither established the native links. See the [readback and reconstruction](https://github.com/kburson/aitm/blob/5ac975b105c3fa495b0160662f1b97d560c06c08/.aitm/stories/011/1199/plan/housekeeping.md). This was a manual bootstrap closeout. Test that path separately from native Core transitions.

## Acceptance criteria

- [ ] Register a built-in Core housekeeping guard, proposed ID `core.closeout.housekeeping-complete`. Add it to the terminal Done state's `onEnter` in the committed workflow selected by `workflow.file`. Preserve existing terminal disposition, signoff, review and delivery checks. Validate required placement, reject missing or misplaced configuration and document adoption for existing profiles.
- [ ] Apply the guard to every supported route into Done, including leaf, epic, batch, recovery and reopened cycles. Validate each required child independently before epic completion. Check the current issue, project item, delivery cycle, target and merged revision. A prior cycle's evidence cannot satisfy a new close.
- [ ] For GitHub and Project 24, read back the native Linked pull requests field and merged PR identity against the delivery ledger. Reject a URL alone, unrelated PR, wrong target or unmerged candidate. For an epic exceeding GitHub's ten manual links, reconcile the complete child-to-PR ledger, native child links and available parent links. Record any overflow explicitly. Require an evidenced disposition for work legitimately delivered without a PR.
- [ ] Verify Size, Estimate, numeric Actual in hours and Actual coverage against accepted evidence, including estimate basis, timing formula, sources and gaps. Check issue-body delivery evidence, Agent Cost table, retrospective and signoff. Keep elapsed time separate from additive effort. Missing billing stays unknown. Reject placeholders, stale values, unsupported zeroes and copied shared totals. Allow Partial or unavailable measures only under an explicit policy with reason, remediation and training exclusion. Preserve legitimate shared-child exceptions.
- [ ] Separate idempotent repair from guard evaluation. Stage required evidence and verify authoritative readback before committing Done or propagating completion. Resolve the current epic dependency on an existing Done event and any acknowledgement ordering without inventing a timestamp or temporarily setting Done. Keep Core provider-neutral through typed evidence and provider adapters.
- [ ] Missing, stale, mismatched or unavailable evidence must hold closure with exact field, expected value, observed value and repair instructions. Recheck after repair. Retrying a timeout must not duplicate receipts, links, cost or timing. Detect external auto-close or manual drift and report incomplete reconciliation. Update the manual delivery checklist with the same field checks. Do not claim Core can intercept independent GitHub edits.
- [ ] Prove the configured workflow blocks the original #1199 failure and a missing child field, then passes after repair. Cover a valid leaf, an epic with twelve PRs, shared work, unavailable provider, wrong revision, partial write, concurrent change and reopen. Use focused unit tests and a controlled provider round trip. Verify native links and board values after success and no premature Done on failure.

## Implementation references

Start with `aitm_core/machine/guards.py`, `machine/obligations.py`, `signoff.py`, `delivery/aggregate_source.py` and the #1199 metrics projection and readback contracts. Confirm the active profile and closeout ordering at pickup. Preserve offline workflows through explicit provider applicability. No historical rewrite, live rollout or automatic reopening is included.
