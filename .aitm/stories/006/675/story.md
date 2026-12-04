---
schema: "aitm.story/v0"
id: 675
title: "[External adapters H09] Qualify authenticated REST and advisory operations"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/675"
parent: 642
children: []
blocking: [696]
blocked-by: [668, 671, 673]
created: "2026-12-02T14:37:02Z"
updated: "2026-12-04T01:29:08Z"
estimate: {"agent-hours": 3.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Qualify authenticated REST and advisory operations

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/675)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · GitHub REST live
**Estimate** · 3.5 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · H02, H05, H07

## Scope

Use the existing account’s authenticated GitHub CLI with explicitly approved private disposable fixtures to qualify pagination, archives and required advisory update/readback.

Primary locations: tools/ci GitHub REST adapter and dedicated qualification entry point.

## Acceptance

- [x] Assert actual authenticated read and permission/missing-resource outcomes and safe restore of any approved preexisting write target. Block execution on missing prerequisites.
- [x] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

## Live qualification

The complete live REST probe passed under the existing account, including advisory mutation, restoration and a real authenticated repository-policy HTTP 403. Independent review accepted the exact tested source tree. [Live qualification receipt](plan/rest-final-qualification.md).


[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-04T01:32:32Z` and the exact landed tree.
