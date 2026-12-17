---
schema: "aitm.story/v0"
id: 1237
title: "[Core] Configure five independent Done entry guards in config.toml"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1237"
parent: 1
children: []
blocking: []
created: "2026-12-17T20:03:43Z"
updated: "2026-12-17T20:10:18.876Z"
estimate: {"agent-hours": 6, "size": "L", "scope": "implementation"}
priority: "P1"
origin: ".aitm/stories/011/1199/plan/housekeeping.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: []
last-branch: "planning"
---

# [Core] Configure five independent Done entry guards in config.toml

## Outcome

As an AITM installation owner, I can configure each state's entry guards, state actions and exit guards independently. I can add, remove or reorder individual Done housekeeping checks without changing Core code. Done requires verified results for every enabled guard.

Parent #1 · P1 · Rank 280 · L · Preliminary estimate 6 implementation agent-hours. Re-estimate at refinement for configuration migration and provider work. Prioritize before the next delivery wave.

## Incident

#1199 and its twelve children reached Closed and Done with empty Project 24 Actual, Actual coverage and Linked pull requests fields. PR URLs in text did not populate native links. See the [housekeeping reconciliation](https://github.com/kburson/aitm/blob/5ac975b105c3fa495b0160662f1b97d560c06c08/.aitm/stories/011/1199/plan/housekeeping.md). Reproduce this manual bootstrap failure separately from native transitions.

## Installation contract

- [ ] New installations provide `config.toml` defining the workflow states. Give every state three explicit ordered lists, `onEnter` for entry guards, `action` for state actions and `onExit` for exit guards. Support empty lists where allowed. Preserve edge guards, lifecycle destinations and existing required safety checks.
- [ ] Reuse Core's existing workflow slots. Today `.aitm.toml` selects `aitm-workflow.toml` through `workflow.file`. Document and test migration, policy pinning and rollback. Preserve existing custom rules and order. Reject conflicting definitions, unknown identifiers, duplicates within a slot and invalid placements before any writes. Keep one authoritative workflow per installation.
- [ ] Include all five guards below in the default Done entry list for this project's GitHub workflow, alongside existing mandatory terminal checks. Each guard has its own registered identifier and can be individually omitted or reordered. No umbrella switch or hidden invocation of disabled guards. Resolve the terminal state by configuration. Preserve provider-neutral Core and offline profiles.

## Five separate Done entry guards

Proposed identifiers, in default housekeeping order. Each owns the indicated update and authoritative readback. A matching current value needs no write.

| Guard | Required behavior |
|---|---|
| `core.closeout.update-linked-pr` | Reconcile native Linked pull requests against merged delivery evidence for the correct repository, target and revision. A URL in text alone fails. Verify child links and the complete epic ledger. Record overflow beyond GitHub's manual limit and explicit no-PR dispositions. |
| `core.closeout.update-actual` | Reconcile Actual in delivery hours and Actual coverage from the accepted timing evidence. Preserve the formula, scope and gaps. Keep wall time separate from cumulative effort. Never copy a shared batch total to a child. |
| `core.closeout.update-disposition` | Map the authoritative terminal outcome to the configured Disposition option and verify the selected value. Reject missing or ambiguous mappings. Never assume every closure was delivered. |
| `core.closeout.update-cost` | Reconcile Cost to the applicable receipt, currency, scope, pricing basis and cutoff. Keep reported, estimated and billed amounts distinct. Prevent double counting and stale totals. Unknown cost must never become zero. |
| `core.closeout.update-blocked` | Recompute Blocked-By for the closing story and affected dependents using the existing dependency projection. Retain unrelated blockers and planning declarations. Verify the resulting fields, including intentionally empty values. Reconcile on reopen. |

## Transition and recovery

- [ ] Separate repeatable provider writes from guard evaluation. Stage and reconcile updates through the existing operation and adapter boundaries. Guard decisions verify fresh evidence for the current issue, project item, cycle and revision. Dry runs and replay must not trigger writes. No disabled guard may perform reads or writes for its own check.
- [ ] Resolve the ordering of Done, delivery acknowledgement, aggregation and dependency projection. Core currently reads a native Done event for epic delivery. Demonstrate successful closeout without requiring an event that the same guard prevents. Keep incomplete work pending and recoverable. Do not temporarily publish Done, invent a receipt or assume external systems update atomically.
- [ ] Hold completion when any enabled guard fails or cannot verify required evidence. Identify the guard, field, expected and observed result, and repair action. Allow partial or unavailable data only through an explicit applicable policy with recorded reason and training exclusion. Retry partial writes safely, recheck for drift and preserve unrelated fields.
- [ ] Cover leaf stories, epics, shared batches, recovery and reopened cycles. Verify children's applicable housekeeping before completing an epic. Retain existing estimate, review, signoff and retrospective requirements. Detect manual or GitHub auto-close drift and provide reconciliation steps for bootstrap operators. External GitHub edits can bypass Core.

## Proof of completion

- [ ] Load a real installation configuration and test all five enabled together, each alone, each removed, reordered execution and an empty optional list. Verify state actions and exit guards remain independent. Confirm one failing enabled guard blocks completion and removing that guard leaves the others active.
- [ ] Test the original #1199 failure, twelve-PR overflow, missing child evidence, wrong or stale values, provider outage, partial writes, timeout after success, concurrent changes, remaining blockers and reopen. Include positive and negative unit tests plus a controlled provider round trip with field-by-field readback and safe retry.
- [ ] Document installation, migration, guard configuration, troubleshooting and the matching manual checklist. Provide an example of adding a future guard without modifying the dispatcher.

Backlog story-body updates are future extensions. This story adds no automatic body rewriting, historical backfill or production rollout.
