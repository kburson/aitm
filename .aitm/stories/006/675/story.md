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

## Delivery status

The complete live REST probe passed under the existing account, including advisory mutation, restoration and a real authenticated repository-policy HTTP 403. Independent review accepted the exact tested source tree. [Live qualification receipt](plan/rest-final-qualification.md).

The story is in Test. [PR #773](https://github.com/kburson/aitm/pull/773) is open on head `8c9f3b886f3b2c22917aebdedec753d153341d6c`. Both required runs started after a delay during GitHub’s reported Actions degradation. The first Core CI attempt failed its existing Linux verification process-cleanup test. The Core code and workflow are unchanged by this PR. The exact candidate passed that test in 15 consecutive local Linux arm64 runs with CPython 3.13.9 and pytest 9.2.0. GitHub accepted the Core failed-job retry. The main Python and quality jobs passed, and the signing collector failed at GitHub artifact custody. The collector-only retry was accepted, but signing requires fresh job artifacts from the same attempt. Core CI passed its retry on the exact candidate. The collector-only retry failed. GitHub has accepted a full rerun of main CI to regenerate the signed evidence on the same commit. [Collector log](https://github.com/kburson/aitm/actions/runs/47239979201/job/144735624899). [First failed job](https://github.com/kburson/aitm/actions/runs/47239979225/job/144730507617). The merge requires exact signed candidate CI. [CI](https://github.com/kburson/aitm/actions/runs/47239979201) · [Core CI](https://github.com/kburson/aitm/actions/runs/47239979225) · [GitHub incident](https://www.githubstatus.com/incidents/v78mpshn6902).

[Independent source review](plan/source-review.md).
