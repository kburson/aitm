---
schema: "aitm.story/v0"
id: 1238
title: "[Core] Provide a Python SDK for third-party workflow guards and actions"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1238"
parent: 1
rank: 480
children: []
blocking: [1438]
created: "2026-12-17T22:25:19Z"
updated: "2026-12-17T22:26:02.996Z"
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

## Outcome

An external developer can build, package, install and test a Python guard and a Python state action using a documented, supported SDK. An installation owner can select those capabilities by ID in the existing workflow without editing Core.

Parent #1 · Proposed P2 · Rank 480 · L · Preliminary estimate 6 implementation agent-hours. Refine the estimate after checking runtime binding and packaging. Schedule after the higher-priority #1237 housekeeping fix. Neither story requires the other to ship.

## Existing foundations

Build on #473 and #483, including #14, #15 and #64. Reuse Core’s extension declarations, Python entry point group `aitm.extensions`, capability registry, placement validation and execution paths. Verify that installed handlers actually run. Discovery of a manifest alone is insufficient.

Keep `.aitm.toml` and its `workflow.file` selection of `aitm-workflow.toml`. Keep the existing ordered, configurable states and `onEnter`, `action`, `onExit` lists.

## Acceptance criteria

- [ ] Define a supported, versioned Python import surface for guard and action authors. Document supported Python and Core versions, package dependencies, compatibility rules, deprecation policy and how an author checks compatibility. Examples must use only supported imports.
- [ ] Provide typed inputs, outputs and lifecycle semantics. A guard reads scoped evidence and returns pass, blocked or unavailable with actionable diagnostics. An action receives scoped context and operation identity and returns validated results through supported effect and evidence interfaces. Explain allowed reads, writes, retry, cancellation, replay and failure behavior.
- [ ] Show how to declare namespaced IDs, versions, allowed placements and action execution mode, package a wheel, register via Python entry points, install, enable, configure, upgrade and remove the extension. Preserve installation policy and existing mandatory Core guards. Document the trust model for installed Python code and avoid exposing credentials in examples or errors.
- [ ] Use the existing dispatcher to run an installed guard on entry and exit and an installed action in the state action list. Demonstrate ordering alongside built-ins, independent placement and removal, and correct behavior under custom state names. No hardcoded workflow or per-extension Core patch.
- [ ] Ship a minimal working example package with a guard that checks a required story field and an action that records a scoped result. Provide a reusable local test harness with sample contexts, assertions for decisions, and a way to test effects without a live repository or service.
- [ ] Test missing or incompatible packages, duplicate or reserved IDs, unsupported slots, invalid returns, exceptions, denied writes and repeated execution. A missing required guard must hold the transition. Dry runs and replay must not duplicate effects. Demonstrate a failure, correction and successful retry.
- [ ] Verify the quickstart end to end in a clean installation using built wheels outside the source tree. Confirm handler execution, observable results and safe removal. Keep unit tests separate from the installed-package integration check.

## Scope boundary

Version 1 supports Python implementations of both guards and actions. Keep capability identity, configuration and behavioral contracts independent of language-specific loading so later SDKs can add languages or runtimes. Defer other runtimes, transport protocols, plugin marketplaces and public distribution. This story authorizes no release or live installation.
