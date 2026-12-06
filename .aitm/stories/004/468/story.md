---
schema: "aitm.story/v0"
id: 468
title: "Make session-owned effort capture and closeout routine in everyday chats"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/468"
parent: null
children: [1038, 1040, 1041, 1042]
blocking: []
blocked-by: []
created: "2026-11-26T15:04:25Z"
updated: "2026-12-06T00:47:03Z"
last-branch: "trunk"
estimate: {"agent-hours": null, "size": null}
priority: "P1"
origin: ".aitm/stories/001/100/story.md"
files: {"draft": null, "events": "events.jsonl", "design": ["design/2026-12-04-desktop-effort-closeout.md"], "plan": ["plan/2026-12-04-desktop-effort-closeout-plan.md", "plan/2026-12-05-desktop-effort-closeout-evidence-revision.md"], "attachments": []}
expansions: []
trips: []
---

# Make session-owned effort capture and closeout routine in everyday chats

## Outcome

Qualify one lightweight, repeatable path for effort capture and closeout in ordinary AITM Codex Desktop chats. Build on the shipped session store and protected planning publisher and retain the owning chat as the source of assignment.

## Acceptance

- Exercise normal story selection, an owner turn and a supervised delegated turn. Enroll before start or dispatch where the route provides that boundary. Verify that later selection changes preserve original story attribution.
- Prove the normal composer path and document any forwarded route that requires exact retained recovery. Recover the final completed turn, including after a restart or interruption, without asking the owner to switch chats or relay records. Leave ambiguous evidence pending and show coverage gaps.
- Settle and publish a sanitized batch through the routine closeout path. Verify protected readback and no-op replay. Record exact route and version, measured overhead, and remaining manual steps. Obtain independent review of the live evidence.

Reuse short-lived session helpers. Global discovery, an always-on monitor and automatic hook trust changes are outside scope. Claude host and nested-route qualification remain in #466 and #467.

[Session capture #457](https://github.com/kburson/aitm/issues/457) · [Bounded closeout proof #461](https://github.com/kburson/aitm/issues/461) · [Superseded epic #100](https://github.com/kburson/aitm/issues/100)

## Research and owner review

[Independently reviewed design](design/2026-12-04-desktop-effort-closeout.md) · [Completed research spike #1038](../../010/1038/story.md) · [Implementation plan](plan/2026-12-04-desktop-effort-closeout-plan.md) · [Independent review](plan/reviews/2026-12-04-independent-plan-review.md)

The independent reviewer passed the revised plan for owner review. The story remains open. The first execution gate is proving idle final-turn recovery and authorized writer handoff on the current supported Desktop tuple.


## Desktop runtime qualification spikes

The forwarded route has [verified idle protected readback](attachments/2026-12-05-idle-forwarded-publication.md). These follow-up spikes collect the remaining runtime evidence before implementation planning.

- [#1040 Qualify ordinary Desktop composer completion for #468](../../010/1040/story.md)
- [#1041 Characterize the current Desktop child rollout for #468](../../010/1041/story.md)
- [#1042 Measure same-chat Desktop recovery across restart for #468](../../010/1042/story.md)


## Evidence-led plan revision

The composer, current child and full Desktop restart spikes established the bounded retained-evidence route. [Revised plan for owner review](plan/2026-12-05-desktop-effort-closeout-evidence-revision.md). Candidate implementation and integrated ordinary protected qualification remain open.

## Portability constraint for implementation

The owner approved the evidence-led plan and reaffirmed that AITM is a lightweight, project-level toolkit for workstations on Linux, macOS and Windows. The shared effort store, assignment model, receipt and writer must stay provider-neutral. Select Codex, Claude or Grok through the configured harness adapter. Preserve existing provider and platform behavior and keep the adapter boundary open to future Google Antigravity support.

This story qualifies the Codex Desktop route described in the approved evidence. Keep Desktop version checks, native metadata, app-server reads and macOS-specific launch or resume probes inside an optional Codex Desktop integration. Generic install, selection, receipt handling and publishing must work without Codex or macOS services. Use the existing portable package, Python and Git facilities. Unsupported route and platform combinations retain normal execution and an honest capture gap. Cross-platform package tests and provider regressions gate delivery; new live Claude, Grok and Antigravity route claims require their own qualification.


## Delivery checkpoint

The candidate returned to Dev on Project 24 after its [formal source review](attachments/delivery/2026-12-05-pr-1043-source-review.md) requested changes. The [ordinary composer pilot](attachments/2026-12-05-marker-free-composer-control.md) verified an idle final-turn receipt on protected planning. The delivery candidate adds explicit authorization after exact binding, packaged restart recovery and supervised child settlement. The isolated closeout reached the existing Git writer and replayed without creating another commit. The packaged child and recovery commands also operated on the exact retained Desktop evidence in private stores.

[Draft PR #1043](https://github.com/kburson/aitm/pull/1043) targets trunk. Exact-head hosted checks passed. The [final live evidence](attachments/2026-12-05-marker-free-composer-control.md#final-candidate-restart-to-protected-closeout) verifies automatic same-chat restart recovery and protected publication on the draft candidate. Formal merge review and delivery remain pending.

The replacement candidate is in Test. The independent review findings were addressed locally and fresh exact-head checks are running. The live supervised-child and Desktop queue checks remain open. [Replacement candidate](https://github.com/kburson/aitm/pull/1043)

The exact replacement candidate passed hosted checks, independent source review, and the live Desktop queue control. Project 24 reflects In review pending verified delivery.

## Delivered

[PR #1043](https://github.com/kburson/aitm/pull/1043) merged into trunk at `a140ff66a7d87d7f3cd4dad0ff43faf46f8c7c55`. The exact landed tree, trunk CI, and macOS and Windows checks passed verification. The issue is Closed and Project 24 is Done. [Signed delivery record](retro/2026-12-05-468-delivery.md)
