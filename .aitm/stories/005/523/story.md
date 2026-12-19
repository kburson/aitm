---
schema: "aitm.story/v0"
id: 523
title: "[Epic] M8 Adaptive agent-effort estimation rubric"
kind: "epic"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/523"
parent: 1
rank: 490
children: []
blocking: []
blocked-by: [51, 72, 229, 522, 1199]
created: "2026-11-27T05:59:08Z"
updated: "2026-12-16T03:05:34Z"
last-branch: "planning"
estimate: {"agent-hours": 21.5, "size": "Feature", "scope": "milestone refinement forecast"}
priority: "P3"
origin: ".aitm/drafts/2026-11/20261108-1310-rubric"
files: {"draft": "draft.md", "events": "events.jsonl", "design": ["design/rubric-design.md"], "plan": [], "attachments": []}
expansions: []
trips: []
---

# [Epic] M8 Adaptive agent-effort estimation rubric

[#523](https://github.com/kburson/aitm/issues/523) · Parent [#1](../../000/1/story.md) · Backlog

## Scope

Build and validate an optional, adaptive story-effort estimator using released Core records, qualified Actual, and the sealed corpus from [#522](https://github.com/kburson/aitm/issues/522).

## Prerequisites

Native prerequisites include [#51](https://github.com/kburson/aitm/issues/51), [#72](https://github.com/kburson/aitm/issues/72), [#229](https://github.com/kburson/aitm/issues/229), [#522](https://github.com/kburson/aitm/issues/522) and [#1199](https://github.com/kburson/aitm/issues/1199).

#229 is the tracked qualified-Actual route. #228 may replace that edge after equivalent evidence has been verified and the dependency decision recorded.

## Design

[Draft design](design/rubric-design.md) · [Graduated draft](draft.md) · [Native readback](../../000/1/plan/2026-11-26-m7-m8-graduation.json). Size, estimate, and bounded child decomposition remain for refinement.

## Reviewed sizing and delivery order

**Rank 490 · Feature · 21.5 implementation agent-hours.** Installed adaptive estimator and fixture-qualified feedback pipeline. Real-data model activation has separate sufficiency and evaluation gates. [Claude Opus 5.5 XPR](design/reviews/spec/2026-11-27-rubric-design-review-e3cc08fe8be7c89350666f9039583e47/review-e3cc08fe8be7c89350666f9039583e47-review-manifest.md).

## Effort eligibility after #522

#1199 is a required predecessor to this epic. Retain the existing Core and history prerequisites. Use #1211 eligibility decisions and #1210 reconciliation evidence before fitting or evaluating an effort estimator.

- [ ] Match a recorded pre-work effort estimate to complete, independently attributed Agent Effort for the same scope and version. Native Actual alone cannot establish engaged agent-hours.
- [ ] Reject elapsed-only windows, backfilled estimates, retrospective timing proxies, cancellation zeros, unknown shared allocations and overlapping parent/child examples. Retain auditable exclusion reasons and keep related deliveries together in evaluation splits.
- [ ] Preserve the #522 corpus finding of zero eligible training rows under its original evidence. Demonstrate the insufficient-data outcome and retain the independent sample sufficiency, baseline and held-out evaluation gates before numeric activation.
