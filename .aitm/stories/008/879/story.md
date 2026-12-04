---
schema: "aitm.story/v0"
id: 879
title: "[Toolkit] Track deferred platform validation in story delivery"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/879"
children: []
blocking: []
blocked-by: [878]
created: "2026-12-04T05:27:09Z"
updated: "2026-12-04T16:03:46Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Track deferred platform validation in story delivery

As an AITM maintainer, I want the toolkit to track deferred macOS and Windows validation and act on verified failures, so a runner queue cannot stop delivery and a real regression can be repaired before more ordinary work proceeds.

### Acceptance criteria

- Keep macOS and Windows execution in the isolated scheduled sweep, including manual recovery through that same sweep. Required Linux CI, review, trusted verification and exact landed Linux CI govern ordinary delivery. A queued or unregistered native run never holds PR merge, story closure or dependent story starts.
- By story closure, register an idempotent, durable `scheduled — deferred` receipt for each affected platform or shared batch. Link it from both the delivery PR and the story. Record the request ID, PR and story, exact landed trunk SHA, platform and check selectors, sweep slot or queue key, registration time in UTC, and triage owner. A request can exist before GitHub creates a run.
- Append the authenticated run, attempt, tested SHA and outcome when available. When the sweep tests a newer trunk snapshot, verify ancestry and coverage of the requested checks before reconciling that receipt. Preserve the original request and evidence history through retries and duplicate deliveries.
- Surface stale requests and infrastructure failures promptly for triage and recovery in the isolated sweep. A verified native test failure establishes a hold on ordinary story starts and acceptance. Report the failing IDs, exact SHA and attempt, affected stories, and repair owner. Pending, canceled, and infrastructure-only attempts preserve the previous hold decision. Allow repair and revalidation work to proceed during the hold.
- Clear the hold only with verified passing evidence for the affected native checks on trunk containing the repair. Link the clearing evidence to the original failure. Reopen a completed story only when the failure is attributable to its delivery.
- Exercise registration, reconciliation, admission and recovery with Linux fixtures. Keep the existing category advisory #418 separate. Exact qualification and support claims require their existing evidence.

Depends on #878 for isolated sweep evidence. Related to #642, #694 and #877. Use the [recorded policy](https://github.com/kburson/aitm/blob/planning/.aitm/stories/006/694/plan/deferred-platform-validation.md).

Estimate 4 active agent-hours. Keep the work in the toolkit's existing story and evidence paths. If refinement shows the work exceeds this estimate, split independently deliverable slices before implementation and retain these criteria as the shared policy.

[Refinement and implementation plan](plan/implementation.md) · [First reconciliation case](../878/retro/deferred-native-validation.md).

[Linked PR #1037](https://github.com/kburson/aitm/pull/1037) · [Delivery sign-off and Agent Cost](retro/delivery.md).
