---
schema: "aitm.story/v0"
id: 1456
title: "Make existing planning history usable"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1456"
parent: 1455
rank: 10
priority: "P1"
children: []
blocking: [1458]
created: "2026-12-25T19:03:05Z"
estimate: {"agent-hours": 4, "size": "M"}
files: {"draft": null, "events": "events.jsonl", "design": ["design/delivery.md"], "plan": ["plan/index.md", "plan/delivery-checklist.md", "plan/delivery.md", "plan/results.md", "plan/approval-a/plan.md", "plan/approval-a/results.md"], "attachments": []}
expansions: []
trips: []
blocked-by: []
last-branch: "planning"
updated: "2026-12-26T14:15:40Z"
---

# Make existing planning history usable

## Retrospective PR correction · 27 December 2026

The original work went directly to planning. The earlier assertion that Linked PR was inapplicable is superseded. This follow-up provides a reviewable trace of the work after closure. It does not establish prior PR approval, change the delivery date or repeat the correction.

| Planning record | What it establishes |
|---|---|
| [Relationship correction](https://github.com/kburson/aitm/commit/4125aac478d43f79d8e3e210b7f881316c776a76) | Removed the superseded #135 prerequisite of #129 and preserved #300. |
| [Replay and review](https://github.com/kburson/aitm/commit/b1c7394fa425630c31f2f8a7a231f48e447112d6) | Preserved the disconnected checks and the independent review of the results. |
| [Closeout](https://github.com/kburson/aitm/commit/d601181ce03aac802e6b1f5e646f737290b09d23) | Recorded completion under Approval A and partial costs. |

The original delivery covers planning history and disconnected verification only. No hosted dependency correction or activation is claimed.

## Approval A · 26 December 2026

Recorded the removal of #135 as a prerequisite of #129 in both planning event streams. #300 remains. Both disconnected conversions, recovery, restore and all 52 issuance checks passed. No live migration or hosted relationship changes. Linked PR is inapplicable to this planning-only correction.

[Approval A evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1456/plan/approval-a/results.md) · [Direct Grok 4.7 High XPR](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1456/plan/approval-a/reviews/results/validation.txt)

Partial Actual through 2026-12-26T14:15:00Z includes about 53 elapsed minutes across measured windows, including waits and overlapping closeout time. Project Cost is the known XPR subtotal. Author usage and billed amounts are unknown.

## Agent Cost

| Participant | Duration ms | Cached input | New input | Output | Provider USD | Billed USD |
|---|---:|---:|---:|---:|---:|---:|
| Codex author and responder | unknown | unknown | unknown | unknown | unknown | unknown |
| Grok 4.7 High design round 1 | 221621 | 8832 | 13980 | 18018 | 0.04776456 | unknown |
| Grok 4.7 High plan round 1 | 340183 | 8832 | 15069 | 26479 | 0.06576552 | unknown |
| Grok 4.7 High results round 1 | 255339 | 8832 | 20572 | 20101 | 0.05649644 | unknown |
| Grok 4.7 High cancelled attempt | 128442 | 8832 | 12911 | 12427 | 0.035632 | unknown |
| Grok 4.7 High plan round 1 | 133704 | 8832 | 12913 | 12561 | 0.03590672 | unknown |
| Grok 4.7 High plan round 2 | 171466 | 21632 | 15757 | 14321 | 0.04360704 | unknown |
| Grok 4.7 High plan round 3 | 132758 | 37376 | 15841 | 11213 | 0.04000032 | unknown |
| Grok 4.7 High results round 1 | 308546 | 8832 | 19002 | 28636 | 0.07284024 | unknown |
| Known XPR subtotal | 1692059 | 112000 | 126045 | 143756 | 0.39801284 | unknown |

Provider-reported new input excludes separately counted cache reads. Output includes reasoning. Durations may overlap. Exact active engagement, Codex usage and billing are unknown.

[Design](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1456/design/delivery.md) · [Plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1456/plan/delivery.md)

Parent #1455 · Rank 10 · P1 · 4 h upper estimate

[Design](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1455/design/delivery.md) · [Plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1455/plan/delivery.md)

## Acceptance and execution

3–4 h. No predecessor. Reuse the #1402 M1 inventory checks and installed migration. Pin the entire history, including this intake. In two independent disconnected copies verify complete Git object availability, input refs and restore media. Capture every tracked input by path, mode and digest. Run installed migrate v0 dry-run twice, classify each event and compare relationship sets, opaque evidence and the original 52 issuance reservations by identity plus additions. Reject unknown mandatory input and stale expected tip without changing either ref.

Prepare against the exact planning tip using the selected configuration. Inspect the proposal and commit only the required declaration and validated historical bindings on the copy's code branch. Preserve identity across trials. Permit only individually explained deviations. Predict again under committed authority. Apply on copies using the expected tip. Compare the predicted tree or documented deterministic content with both outputs. Verify the installed store, complete legacy ancestry, all story identities, history, parent and dependency edges, preserved attachments and effective issuance fences. Interrupt at publication, restart in a fresh process and independently reconcile before retry. Demonstrate a single result and byte-equivalent restoration of original files and refs in a fresh directory. Deliver the candidate manifest, replay instructions, recovery decision table and reviewed result. Any loss, unresolved required cutover item or unprotected reservation fails.

Apply the common controls in the accepted plan. No authority for live activation or subject operations. A hold leaves this story open.
