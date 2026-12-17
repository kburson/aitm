---
schema: "aitm.story/v0"
id: 1237
title: "[Core] Compose independently assignable housekeeping guards in config.toml"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1237"
parent: 1
children: []
blocking: []
created: "2026-12-17T20:03:43Z"
updated: "2026-12-17T20:11:42.798Z"
estimate: {"agent-hours": 6, "size": "L", "scope": "implementation"}
priority: "P1"
origin: ".aitm/stories/011/1199/plan/housekeeping.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: []
last-branch: "planning"
---

# [Core] Compose independently assignable housekeeping guards in config.toml

## Outcome

As an AITM installation owner, I can configure each state's entry guards, state actions and exit guards independently. I can add, remove or reorder individual Done housekeeping checks without changing Core code. Done requires verified results for every enabled guard.

Parent #1 · P1 · Rank 280 · L · Preliminary estimate 6 implementation agent-hours. Re-estimate at refinement for configuration migration and provider work. Prioritize before the next delivery wave.

## Incident

#1199 and its twelve children reached Closed and Done with empty Project 24 Actual, Actual coverage and Linked pull requests fields. PR URLs in text did not populate native links. See the [housekeeping reconciliation](https://github.com/kburson/aitm/blob/5ac975b105c3fa495b0160662f1b97d560c06c08/.aitm/stories/011/1199/plan/housekeeping.md). Reproduce this manual bootstrap failure separately from native transitions.

## Installation contract

- [ ] New installations provide `config.toml` defining the workflow states. Give every state three explicit ordered lists, `onEnter` for entry guards, `action` for state actions and `onExit` for exit guards. Support empty lists where allowed. Preserve edge guards, lifecycle destinations and existing required safety checks.
- [ ] Reuse Core's existing workflow slots. Today `.aitm.toml` selects `aitm-workflow.toml` through `workflow.file`. Document and test migration, policy pinning and rollback. Preserve existing custom rules and order. Reject conflicting definitions, unknown identifiers, duplicates within a slot and invalid placements before any writes. Keep one authoritative workflow per installation.
- [ ] Include all guards below in the default Done entry list for this project's GitHub workflow, alongside existing mandatory terminal checks. Each guard has its own registered identifier and can be individually omitted or reordered. No umbrella switch or hidden invocation of disabled guards. Resolve the terminal state by configuration. Preserve provider-neutral Core and offline profiles.

## Independently assignable state guards

Each row is one registered guard with its own result, evidence and remediation. Assign each by ID to an applicable state’s `onEnter` or `onExit` list. The order below is the default Done entry composition. The runtime follows the configured state graph and list order. For example, an installation may check Size and Estimate before Dev and repeat either check at Done.

| Proposed guard ID | Responsibility |
|---|---|
| `core.closeout.verify-merged-revision` | Verify the delivery ledger against the merged PR, repository, target branch and delivered commit or tree for this cycle. Require an explicit disposition for legitimate PR-free work. |
| `core.closeout.update-linked-pr` | Reconcile native Linked pull requests with the accepted delivery ledger. Reject text-only links. Reconcile epic overflow against the full ledger and child links when GitHub caps manual references. |
| `core.closeout.verify-size` | Check that Size is present, allowed by the active profile and matches the accepted sizing record. |
| `core.closeout.verify-estimate` | Check Estimate, units, scope and basis against the accepted estimate. Preserve revisions and flag unsupported placeholders. |
| `core.closeout.update-actual` | Reconcile Actual in delivery hours from accepted timing evidence. Check formula and scope. Keep elapsed time separate from additive effort. Never copy a shared total onto children. |
| `core.closeout.update-actual-coverage` | Independently reconcile Actual coverage to the timing evidence, gaps, calculation method and training eligibility. Reject a verified label on reconstructed data. |
| `core.closeout.update-disposition` | Reconcile Disposition to the authoritative terminal outcome using the configured mapping. Reject missing or ambiguous mappings. |
| `core.closeout.verify-agent-cost` | Validate the issue’s Agent Cost table and supporting receipts by actor and scope. Check cached input, new input, output, pricing basis and explicit unknowns. Do not double count shared work. |
| `core.closeout.update-cost` | Reconcile the board Cost field with accepted cost evidence, currency and cutoff. Keep reported, estimated and billed amounts separate. Never convert an unknown amount to zero. |
| `core.closeout.update-blocked` | Recompute Blocked-By for the closing story and affected dependents. Preserve planning declarations and unrelated blockers. Confirm intentionally empty results and reconcile on reopen. |
| `core.closeout.verify-retrospective` | Require a dated retrospective for the current delivery with outcome, evidence, gaps and lessons. A signoff alone cannot satisfy this check. |
| `core.closeout.verify-signoff` | Verify the required signers, verdict, scope, delivery revision and cycle. Reject stale approvals even when a retrospective exists. |
| `core.closeout.verify-child-housekeeping` | For epics, verify each required child’s current closeout evidence against its applicable profile. Identify the child and failed requirement. Do not run child mutations or infer completion from Done alone. |
| `core.closeout.verify-readback` | Independently re-read authoritative provider fields and native relationships after updates. Compare against expected evidence, detect drift or partial writes and retain a reconciliation receipt. Support verification of existing values without running update guards. |

Each update reconciles only its own field or relationship and confirms its own result. Matching values need no write. The readback guard adds a separate check across the configured evidence set. It must observe all configured writes before completion. Reject an invalid ordering during configuration validation. Removing it leaves individual update confirmations intact. Verification guards are read-only. No guard implicitly enables a sibling. Existing mandatory lifecycle protections remain in force.

## Transition and recovery

- [ ] Separate repeatable provider writes from guard evaluation. Stage and reconcile updates through the existing operation and adapter boundaries. Guard decisions verify fresh evidence for the current issue, project item, cycle and revision. Dry runs and replay must not trigger writes. No disabled guard may perform reads or writes for its own check.
- [ ] Resolve the ordering of Done, delivery acknowledgement, aggregation and dependency projection. Core currently reads a native Done event for epic delivery. Demonstrate successful closeout without requiring an event that the same guard prevents. Keep incomplete work pending and recoverable. Do not temporarily publish Done, invent a receipt or assume external systems update atomically.
- [ ] Hold completion when any enabled guard fails or cannot verify required evidence. Identify the guard, field, expected and observed result, and repair action. Allow partial or unavailable data only through an explicit applicable policy with recorded reason and training exclusion. Retry partial writes safely, recheck for drift and preserve unrelated fields.
- [ ] Cover leaf stories, epics, shared batches, recovery and reopened cycles. Verify children's applicable housekeeping before completing an epic. Retain existing estimate, review, signoff and retrospective requirements. Detect manual or GitHub auto-close drift and provide reconciliation steps for bootstrap operators. External GitHub edits can bypass Core.

## Proof of completion

- [ ] Load a real installation configuration and test the full default composition, each alone, each removed, reordered execution and an empty optional list. Verify state actions and exit guards remain independent. Confirm one failing enabled guard blocks completion and removing that guard leaves the others active.
- [ ] Test every identifier at an applicable non-default state or exit slot. Prove that merged-revision verification and native linking, Actual and coverage, Agent Cost evidence and board Cost, and retrospective and signoff each work independently. Test readback alone, drift after an acknowledged write, and disabled guards with no hidden side effects.
- [ ] Test the original #1199 failure, twelve-PR overflow, missing child evidence, wrong or stale values, provider outage, partial writes, timeout after success, concurrent changes, remaining blockers and reopen. Include positive and negative unit tests plus a controlled provider round trip with field-by-field readback and safe retry.
- [ ] Document installation, migration, guard configuration, troubleshooting and the matching manual checklist. Provide an example of adding a future guard without modifying the dispatcher.

Backlog story-body updates are future extensions. This story adds no automatic body rewriting, historical backfill or production rollout.
