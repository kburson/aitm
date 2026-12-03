---
schema: "aitm.story/v0"
id: 796
title: "[External adapters H08 bootstrap follow-up] Share the pinned GitHub CLI release bootstrap"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/796"
parent: 642
children: []
blocking: [695]
blocked-by: [674]
created: "2026-12-03T08:43:22Z"
updated: "2026-12-03T10:00:10Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Share the pinned GitHub CLI release bootstrap

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/796)

Part of #642. Blocks #695. Estimated active effort **4 hours**. Dependencies #674. Deliver independently to `trunk`.

Route scheduled and category sweep pinning through one release bootstrap adapter. Select the existing reviewed Linux x86-64 and Darwin arm64 asset and exact SHA-256, verify before unpacking, and return a privately installed absolute executable. Exercise checksum, archive entry and truncation failures with synthetic input and reuse the actual offline CLI witness. Preserve CI signing bootstrap, Git checkout checks and APFS capability handling.

Confirmed by the [exact source guard audit](https://github.com/kburson/aitm/blob/40022f2123fb1e1de6c3b3b87e23776b7d94ead9/tools/ci/external_call_policy.json). Use the [accepted adapter design](https://github.com/kburson/aitm/pull/644). Require independently reviewed exact-candidate CI and signed trunk verification.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T10:03:31Z` and the exact landed tree.
