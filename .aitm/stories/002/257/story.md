---
schema: "aitm.story/v0"
id: 257
title: "[M6 V11] Qualify timing replay and board-to-view parity"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/257"
parent: 1171
children: []
blocking: [260]
blocked-by: [252, 258]
created: "2026-11-12T00:33:01Z"
updated: "2026-12-16T03:05:34Z"
last-branch: "planning"
estimate: {"agent-hours": 3.5, "size": null, "scope": "proposed implementation estimate"}
priority: "P2"
origin: ".aitm/stories/002/247/plan/2026-11-11-247-m6-viewer-decomposition.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
---

# [M6 V11] Qualify timing replay and board-to-view parity

[GitHub issue #257](https://github.com/kburson/aitm/issues/257) · [M6 #247](../247/story.md) · [Decomposition section](../247/plan/2026-11-11-247-m6-viewer-decomposition.md#v11-257)

Proposed implementation estimate **3.5 agent-hours**. Internal predecessors: #252, #258.

Supported timing scope from #229 (native) or #228 (legacy), plus M2 field/readback contract. Declare supported path at JIT; an unselected path remains explicitly unsupported.

## Acceptance criteria

- [ ] Compare direct, descendant and inclusive Actual and wait/elapsed scope against the same pinned approved view and verified board values. Include #227 shared fixtures and #139 pilot as preserved historical inputs.
- [ ] Verify independent timing freshness when usage is absent, scoped unsupported evidence, exact decimal board rounding and live authorized readback. Keep pricing outside timing parity.
- [ ] Prove stable pinned replay and document differences attributable to scope or watermark.

Require an independently reviewed and accepted item-specific JIT implementation plan at pickup. Recheck source, prerequisites, scope, file ownership and estimate then.

## Deferred scope

[Parent #1171](../../011/1171/story.md) supersedes the original parent. Keep private builds. No deployment or public distribution is authorized. #260 is the last, optional decision.

## Timing parity after #522

Use the versioned #1199 contract and the private evidence from #1208, #1209 and #1210 when qualifying the selected M6 path. Keep #1171 hosting restrictions and the existing prerequisites. Recheck the preliminary estimate at pickup.

- [ ] Compare Actual in delivery hours and Agent Effort in agent-hours separately at the same cutoff. Show gross request-to-report time, documented user-only pauses, parked and reopened gaps, final validation after issue closure and overlapping CI. Compare elapsed time once across concurrent work and sum verified engagement per actor.
- [ ] Replay six sequential one-hour workers, six concurrent workers and a concurrent half-hour coordinator. Verify 6 h / 6 agent-hours, 1 h / 6 agent-hours and 1 h / 6.5 agent-hours respectively. Include staged handoffs and a shared #522-style batch with unknown child attribution.
- [ ] Verify unit, basis, coverage, freshness and four-decimal rounding per measure across source, board and viewer. Preserve historical Delivery v1, reconstructed windows and placeholders with distinct labels. Hold invalid comparisons and zero-denominator concurrency. Missing pricing must leave timing intact.
- [ ] Retain sanitized side-by-side readback and explain every discrepancy. Local fixture replay does not satisfy the separately authorized hosted parity check.

## #1199 controlled fixture handoff

Replay the [timing and overlap cases](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1210/plan/qualification.md#controls-and-fixture-handoff) with the [pinned worksheet tests](https://github.com/kburson/aitm/blob/0edce47af26f6db957664cc97a36cd3062af9ca2/packages/aitm-core/tests/unit/test_metrics_qualification.py), [controlled board mapping](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1208/plan/projection.md) and [private viewer demo](https://github.com/kburson/aitm/blob/0edce47af26f6db957664cc97a36cd3062af9ca2/packages/aitm-viewer/README.md#private-metrics-v2). Compare the six-worker matrix and the shared batch separately. A shared parent duration provides no verified child split. These controls leave live qualification and hosted parity pending.
