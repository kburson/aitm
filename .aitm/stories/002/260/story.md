---
schema: "aitm.story/v0"
id: 260
title: "[M6 V13] Qualify M6 release and publish the viewer tutorial"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/260"
parent: 1171
children: []
blocking: []
blocked-by: [258, 257, 259]
created: "2026-11-12T00:33:04Z"
updated: "2026-12-14T04:13:53Z"
last-branch: "planning"
estimate: {"agent-hours": 3.5, "size": null, "scope": "proposed implementation estimate"}
priority: "P2"
origin: ".aitm/stories/002/247/plan/2026-11-11-247-m6-viewer-decomposition.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
---

# [M6 V13] Qualify M6 release and publish the viewer tutorial

[GitHub issue #260](https://github.com/kburson/aitm/issues/260) · [M6 #247](../247/story.md) · [Decomposition section](../247/plan/2026-11-11-247-m6-viewer-decomposition.md#v13-260)

Proposed implementation estimate **3.5 agent-hours**. Internal predecessors: #258, #257, #259.

Applicable supported hosted and local scope, exact released package dependencies and aggregate verification.

## Acceptance criteria

- [ ] Qualify and release the separately installable aitm-viewer distribution through the approved package delivery route at pickup. Pin exact released Core and any required extension versions. Exercise clean install, prebuilt static assets, offline fallback and latest hosted readback.
- [ ] Publish the operator tutorial and TypeScript/schema-generation rationale. Cover refresh, missing data, supported timing/price scope and Discuss.
- [ ] Retain exact reviewed source, distribution digest, release identity and aggregate verification. Keep the milestone's eventual completion with its owner.

Require an independently reviewed and accepted item-specific JIT implementation plan at pickup. Recheck source, prerequisites, scope, file ownership and estimate then.

## Deferred scope

[Parent #1171](../../011/1171/story.md) supersedes the original parent. Keep private builds. No deployment or public distribution is authorized. #260 is the last, optional decision.
