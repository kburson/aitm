---
schema: "aitm.story/v0"
id: 690
title: "[External adapters R12] Separate actual linter CLI contracts from file-check policy"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/690"
parent: 642
children: []
blocking: [695]
blocked-by: [647, 656]
created: "2026-12-02T14:37:12Z"
updated: "2026-12-03T10:48:40Z"
estimate: {"agent-hours": 3.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Separate actual linter CLI contracts from file-check policy

[Collection plan](../642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/690)

Part of #642. Follow the [accepted design and exact-digest reviews](https://github.com/kburson/aitm/pull/644).

**Interface** · CI linter CLI
**Estimate** · 3 active hours
**Delivery target** · One story PR directly to `trunk`
**Prerequisites** · C03, G09

## Scope

Expose typed Markdown and YAML linter invocation and diagnostics. Keep tracked path decisions and schema/policy separate.

Primary locations: tools/ci/file_checks.py, tools/ci/tests/test_file_checks.py.

## Acceptance

- [ ] Keep one representative real exit/diagnostic check per relied-on CLI. Reclassify seeded workflow tests with exact catalog and coverage mapping.
- [ ] Preserve existing behavior and applicable gates. Move any affected workflow assertions to fake adapters with a named successor for each material assertion.
- [ ] Run the focused checks and exact-candidate CI. Record runtime, version, host, and qualification limits for affected external contracts.

Keep the estimate at four hours or less. Split additional work into separate labeled P2 stories assigned to `kburson`.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T10:51:59Z` and the exact landed tree.
