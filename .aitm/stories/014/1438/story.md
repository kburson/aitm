---
schema: "aitm.story/v0"
id: 1438
title: "[Core] Run customer-defined workflow guards and actions through standard aitm commands"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1438"
parent: 1
rank: null
priority: null
children: []
blocking: []
blocked-by: [1238]
created: "2026-12-24T15:30:33Z"
updated: "2026-12-24T15:31:10Z"
last-branch: "planning"
estimate: {"agent-hours": null, "size": null}
origin: "https://github.com/kburson/aitm/issues/1438"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
---

# [Core] Run customer-defined workflow guards and actions through standard aitm commands

## User story

As an AITM installation owner, I want to install and enable a customer extension once so that people and agents can use the standard `aitm` commands throughout the state walk without a custom launcher, injected service ports or customer-specific Core changes.

Parent #1. Related to #1238, which covers the supported Python SDK, packaging and authoring experience. This story owns transparent execution in the installed CLI and the Coast acceptance test. Coordinate the shared registration contract during refinement and reuse existing work.

## Current gap

At Core revision `8a6e0056c`, the registry can resolve declared capability IDs. The working Coast lab still supplies guard and action handlers through its own `coast promote` and `coast sync` commands. The stock CLI must resolve the same implementations itself, including in a fresh process.

## Acceptance criteria

- [ ] An external wheel registers versioned guard and action implementations via the supported extension contract. Install the wheel, enable its name in committed `.aitm.toml`, and select its IDs in the workflow. Require no edits to the installed Core package, per-extension dispatch branches, shell aliases, monkey patches or wrapper commands.
- [ ] Compose eligible handlers consistently for `aitm promote`, `aitm explain`, `aitm sync` and `aitm actions retry`, including recovery after restart. Preserve built-in rules, required checks, configured ordering, enforcement mode, scope and existing workflows without extensions. Support permitted entry and exit guards and queued state actions.
- [ ] Explain reports the applicable guard, decision and actionable reason for the same inputs as promotion. Explanation and dry runs leave state, evidence and external effects unchanged.
- [ ] Reject conflicting ownership, duplicate or reserved IDs, invalid placements, incompatible versions and invalid results. Missing, disabled or failing required handlers produce actionable diagnostics and cannot silently pass an enforced guard or mark an action complete. Preserve pending work for safe recovery.
- [ ] Bind action results to the original operation, owner, capability version and story scope. Reconcile an uncertain result before retrying. A retry or restart must not duplicate the external effect or reuse approval for a different revision.

## Required end-to-end acceptance test — Coast

Ship a reproducible Coast fixture and test it outside the source checkout with clean, separately built Core and customer wheels. Invoke installed commands in fresh processes. The test driver may orchestrate commands and simulate the reviewer, but must never inject handlers or call Core internals to drive transitions.

1. Create a disposable local Git repository. Enable `coast` and enforcement. Insert this state between Backlog and Design, preserving the rest of the default workflow.

```toml
[[states]]
id = "pilot"
label = "Pilot approval"
onEnter = ["core.story.description-complete"]
action = ["coast.request-review"]
onExit = ["coast.pilot-approved"]
```

2. Create, describe and bind a tide-station pilot story with stock AITM commands. Use `aitm promote` to enter Pilot approval. Verify one pending action. Run `aitm sync` twice and verify one durable request and one completed action with a matching proof reference.
3. Before approval, run `aitm explain` and attempt promotion to Design. Confirm the named guard reports pending approval, promotion is refused and the story remains in Pilot approval.
4. Approve the exact request through the fixture’s local reviewer interface. Repeat explanation and promotion. Verify a passing guard, the same request reference in the journal and a transition to Design. Reject stale or unrelated approvals.
5. In a separate fault case, lose acknowledgement after recording the request. Restart and run `aitm actions retry` with the retained action key. Verify one external request and a reconciled result. Exercise disabled and incompatible extensions without bypassing required checks.

## Completion evidence

- [ ] Add isolated tests for resolution, diagnostics, guard decisions and replay. Retain the installed Coast test as the external CLI acceptance check. Capture the commands, exit statuses, state history, receipts and request counts.
- [ ] Document the wheel installation, configuration, standard commands, expected results and troubleshooting. The reviewer fixture can use local SQLite. No live service, public release or production approval system is required.
