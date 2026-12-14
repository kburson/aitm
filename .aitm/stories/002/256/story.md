---
schema: "aitm.story/v0"
id: 256
title: "[M6 V09] Qualify the private viewer in CI with synthetic data"
kind: "story"
state: done
linked-pr: "https://github.com/kburson/aitm/pull/1172"
issue: "https://github.com/kburson/aitm/issues/256"
parent: 247
children: []
blocking: [258]
blocked-by: [252, 253, 254, 255]
created: "2026-11-12T00:33:00Z"
updated: "2026-12-14T05:25:13Z"
last-branch: "planning"
estimate: {"agent-hours": 3.5, "scope": "CI only"}
priority: "P2"
origin: ".aitm/stories/002/247/plan/2026-11-11-247-m6-viewer-decomposition.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
---

# [M6 V09] Qualify the private viewer in CI with synthetic data

**Done** · [Private completion and Agent Cost](retro/2026-12-13-delivery.md). Earlier requirements below are historical where superseded by the local delivery scope.

[GitHub issue #256](https://github.com/kburson/aitm/issues/256) · [M6 #247](../247/story.md) · [Decomposition section](../247/plan/2026-11-11-247-m6-viewer-decomposition.md#v09-256)

Proposed implementation estimate **3.75 agent-hours**. Internal predecessors: #252, #253, #254, #255.

Use an explicitly authorized synthetic route at JIT. No real-data destination or hosted issue-link claim.

## Original acceptance criteria

- Build the complete static viewer from a pinned safe fixture. Select and qualify a default-branch manual dispatch; evaluate recurring refresh as a separate behavior using measured latency and a declared freshness target.
- Verify that a failed, superseded or stale build retains the last valid artifact. Prove origin, manifest, browser digest, pin, visibility profile and anonymous-access behavior on the authorized synthetic route.
- Keep workflow code on trunk and distinguish viewer refresh from the separate every-push planning audit.

Require an independently reviewed and accepted item-specific JIT implementation plan at pickup. Recheck source, prerequisites, scope, file ownership and estimate then.

## Private pickup

[Accepted local and CI plan](../247/plan/2026-12-13-local/README.md). Use private #72. No deployment. V09 verifies synthetic CI and local recovery only.

## Private completion

[Linked PR #1172](https://github.com/kburson/aitm/pull/1172) · [Delivery, scope and Agent Cost](retro/2026-12-13-delivery.md). Completed on private Core #72. The approved local scope supersedes earlier hosting and release requirements. #1171 retains deferred work.
