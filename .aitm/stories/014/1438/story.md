---
{
  "blocked-by": [
    1238
  ],
  "blocking": [
    1439
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 1438,
  "issue": "https://github.com/kburson/aitm/issues/1438",
  "kind": "story",
  "origin": ".aitm/stories/014/1438/events.jsonl#L1",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "backlog",
  "title": "[Core] Run customer-defined workflow guards and actions through standard aitm commands",
  "trips": []
}
---

# [Core] Run customer-defined workflow guards and actions through standard aitm commands

[Issue](https://github.com/kburson/aitm/issues/1438)

## User story

As an AITM installation owner, I want to install and enable a customer extension once so that people and agents can use the standard `aitm` commands throughout the state walk without a custom launcher, injected service ports or customer-specific Core changes.

Parent #1. Blocked by #1238. Consume its supported SDK and shared Coast wheel, reviewer fixture and workflow fragment. This story owns installed CLI execution and end-to-end qualification. #1439 maintains the presentation and customer labs.

## Current gap

At Core revision `8a6e0056c`, the registry can resolve declared capability IDs. The working Coast lab still supplies guard and action handlers through its own `coast promote` and `coast sync` commands. The stock CLI must resolve the same implementations itself, including in a fresh process.

## Acceptance criteria

- [ ] Resolve installed implementations from #1238 through the committed extension selection and workflow IDs. Load only eligible handlers. Require no edits to the installed Core package, per-extension dispatch branches, shell aliases, monkey patches or wrapper commands.
- [ ] Compose eligible handlers consistently for `aitm promote`, `aitm explain`, `aitm sync` and `aitm actions retry`, including recovery after restart. Preserve built-in rules, required checks, configured ordering, enforcement mode, scope and existing workflows without extensions. Support permitted entry and exit guards and queued state actions.
- [ ] Explain reports the applicable guard, decision and actionable reason for the same inputs as promotion. Explanation and dry runs leave state, evidence and external effects unchanged.
- [ ] Honor the SDK’s registration and result validation at runtime. Surface actionable command diagnostics for rejected registrations and invalid results. Missing, disabled or failing required handlers produce actionable diagnostics and cannot silently pass an enforced guard or mark an action complete. Preserve pending work for safe recovery.
- [ ] Bind action results to the original operation, owner, capability version and story scope. Reconcile an uncertain result before retrying. A retry or restart must not duplicate the external effect or reuse approval for a different revision.

## Required end-to-end acceptance test — Coast

Run the shared Coast fixture from #1238 without duplicating its implementation. Test it outside the source checkout with clean, separately built Core and customer wheels. Invoke installed commands in fresh processes. The test driver may orchestrate commands and simulate the reviewer, but must never inject handlers or call Core internals to drive transitions.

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
- [ ] Document runtime behavior, expected command results and recovery steps for #1439. Reuse the SDK installation guide. The reviewer fixture can use local SQLite. No live service, public release or production approval system is required.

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

