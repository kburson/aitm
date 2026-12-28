---
schema: "aitm.story/v0"
id: 1238
title: "[Core] Provide a Python SDK for third-party workflow guards and actions"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1238"
parent: 1
rank: 620
children: []
blocking: [1438]
created: "2026-12-17T22:25:19Z"
updated: "2026-12-25T18:49:52Z"
estimate: {"agent-hours": 6, "size": "L", "scope": "implementation"}
priority: "P2"
origin: ".aitm/stories/012/1237/story.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: []
last-branch: "planning"
---

# [Core] Provide a Python SDK for third-party workflow guards and actions

## User story

As an extension developer, I want a supported Python SDK so I can implement, package and test workflow guards and actions independently of the AITM command line.

Parent #1. Prerequisite for #1438. P2, rank 480, L. Retain the preliminary six implementation agent-hours pending re-estimation during refinement.

## Scope and handoff

Build on #473 and #483, including #14, #15 and #64. Reuse the existing capability registry, placement validation and `aitm.extensions` entry points. This story owns the authoring contract, standalone test harness and single maintained Coast reference extension. #1438 owns automatic execution in standard AITM commands and installed end-to-end qualification. #1439 owns the customer presentation and tutorial labs.

## Acceptance criteria

- [ ] Publish a supported, versioned Python import surface for typed guard and action implementations, registrations and test contexts. Document Python and Core compatibility, dependency checks, upgrade, deprecation, removal and the trust model for installed code.
- [ ] Specify guard inputs, scoped reads, entry and exit placement, pass/blocked/unavailable results, reasons and evidence. Define action context, allowed effects, operation identity, versioning, receipts, failure, cancellation, retry and replay semantics. Keep credentials out of examples and diagnostics.
- [ ] Let an external wheel declare executable handlers with namespaced IDs, versions, scope, placements and action execution mode. Validate registration, ownership, duplicate or reserved IDs, compatibility, unsupported placements and result types. Keep the underlying capability contract independent of the Python loader.
- [ ] Adapt the existing Coast example into the shared SDK reference package. Use only supported imports. Implement the queued `coast.request-review` action and `coast.pilot-approved` exit guard for Pilot approval between Backlog and Design. Supply the workflow fragment, local reviewer fixture and scoped request receipts. Bind approval to the correct story, revision and visit. Repeated requests must be safe.
- [ ] Provide a reusable standalone harness with synthetic contexts and fake effects. Exercise both Coast handlers, including absent evidence, pending approval, current approval, stale or unrelated approvals, replay, exceptions, invalid returns and denied writes. Test permitted entry and exit slots independently of the CLI.
- [ ] In an isolated environment outside the checkout, install the built SDK/Core and Coast wheels. Discover the registered implementations and invoke them through the harness. Verify outputs, effect counts and safe removal. Document how to build, install, enable, configure and test the extension. Keep isolated tests separate from the package smoke test.

## Completion boundary

A developer can build and exercise Coast without private Core imports, edits to Core or a live service. Hand the same package and fixture to #1438. Stock CLI dispatch, runtime recovery and end-to-end story transitions belong to #1438. Other runtimes, marketplaces and public releases are outside this story.
