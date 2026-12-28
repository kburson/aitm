---
schema: "aitm.story/v0"
id: 252
title: "[M6 V05] Show timing, Cost and evidence coverage in the local viewer"
kind: "story"
state: done
linked-pr: "https://github.com/kburson/aitm/pull/1172"
issue: "https://github.com/kburson/aitm/issues/252"
parent: 247
children: []
blocking: [256, 257, 259]
blocked-by: [248, 251]
created: "2026-11-12T00:32:57Z"
updated: "2026-12-14T05:25:09Z"
last-branch: "planning"
estimate: {"agent-hours": 3.75, "size": null, "scope": "proposed implementation estimate"}
priority: "P2"
origin: ".aitm/stories/002/247/plan/2026-11-11-247-m6-viewer-decomposition.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
---

# [M6 V05] Show timing, Cost and evidence coverage in the local viewer

**Done** · [Private completion and Agent Cost](retro/2026-12-13-delivery.md). Earlier requirements below are historical where superseded by the local delivery scope.

[GitHub issue #252](https://github.com/kburson/aitm/issues/252) · [M6 #247](../247/story.md) · [Decomposition section](../247/plan/2026-11-11-247-m6-viewer-decomposition.md#v05-252)

Proposed implementation estimate **3.75 agent-hours**. Internal predecessors: #248, #251.

The UI can be qualified with safe fixtures and unavailable states. Live timing and Cost are qualified by V11 and V12.

## Original acceptance criteria

- Present Actual, elapsed, owner wait, working wall time, direct/descendant totals and Cost with independent value, coverage, reason, basis and source/verification times.
- Consume V02's versioned preview JSON schema, controlled reason-code and precedence table, and the pinned #139 before/after and synthetic fixtures as compatibility inputs. The product view is a separate Core-backed contract. Define a deterministic mapping from the supported preview schema for shared values, coverage, reasons and evidence times. Reject unsupported versions or lossy mappings. Use the mapped preview fixtures as regressions; keep the legacy reader and bundle off the production runtime path.
- Own the versioned approved metric view over the released Core export. Produce the same pinned metric payload for the local viewer, hosted build and M2 readback comparison, with independent timing and usage watermarks. Preserve the preview semantics without introducing a second timing or pricing fold. Show Unknown, supported Partial and verified zero, and label pricing basis.
- Prove parallel actors, in-turn tools, scope changes, missing usage, stale evidence and exact estimate scope. Keep Partial or Unknown outside calibration. If the view contract and UI exceed four hours at JIT, split them and review the dependency change before pickup.

Require an independently reviewed and accepted item-specific JIT implementation plan at pickup. Recheck source, prerequisites, scope, file ownership and estimate then.

## Private pickup

[Accepted local and CI plan](../247/plan/2026-12-13-local/README.md). Use private #72. No deployment. V09 verifies synthetic CI and local recovery only.

## Private completion

[Linked PR #1172](https://github.com/kburson/aitm/pull/1172) · [Delivery, scope and Agent Cost](retro/2026-12-13-delivery.md). Completed on private Core #72. The approved local scope supersedes earlier hosting and release requirements. #1171 retains deferred work.
