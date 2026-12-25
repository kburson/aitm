---
schema: "aitm.story/v0"
id: 1456
title: "Make existing planning history usable"
kind: "story"
state: "dev"
issue: "https://github.com/kburson/aitm/issues/1456"
parent: 1455
rank: 10
priority: "P1"
children: []
blocking: [1458]
created: "2026-12-25T19:03:05Z"
estimate: {"agent-hours": 4, "size": "M"}
files: {"draft": null, "events": "events.jsonl", "design": ["design/delivery.md"], "plan": ["plan/index.md", "plan/delivery-checklist.md", "plan/delivery.md", "plan/results.md"], "attachments": []}
expansions: []
trips: []
blocked-by: []
last-branch: "planning"
updated: "2026-12-25T19:32:57Z"
---

# Make existing planning history usable

**On hold in Dev.** Two copies produced identical results. The importer still revives the superseded #129 dependency on #135. A [copy-only comparison](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1456/plan/alternative/README.md) removed only that link with two additional observations. Shared correction and activation remain unapproved. [Results](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1456/plan/results.md) · [XPR and evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1456/plan/index.md)

## Agent Cost

| Participant | Duration ms | Cached input | New input | Output | Provider USD | Billed USD |
|---|---:|---:|---:|---:|---:|---:|
| Codex author and responder | unknown | unknown | unknown | unknown | unknown | unknown |
| Grok 4.7 High design round 1 | 221621 | 8832 | 13980 | 18018 | 0.04776456 | unknown |
| Grok 4.7 High plan round 1 | 340183 | 8832 | 15069 | 26479 | 0.06576552 | unknown |
| Grok 4.7 High results round 1 | 255339 | 8832 | 20572 | 20101 | 0.05649644 | unknown |
| Known subtotal | 817143 | 26496 | 49621 | 64598 | 0.17002652 | unknown |

Provider-reported new input excludes separately counted cache reads. Output includes reasoning. Durations may overlap. Exact active engagement, Codex usage and billing are unknown.

[Design](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1456/design/delivery.md) · [Plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1456/plan/delivery.md)

Parent #1455 · Rank 10 · P1 · 4 h upper estimate

[Design](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1455/design/delivery.md) · [Plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1455/plan/delivery.md)

## Acceptance and execution

3–4 h. No predecessor. Reuse the #1402 M1 inventory checks and installed migration. Pin the entire history, including this intake. In two independent disconnected copies verify complete Git object availability, input refs and restore media. Capture every tracked input by path, mode and digest. Run installed migrate v0 dry-run twice, classify each event and compare relationship sets, opaque evidence and the original 52 issuance reservations by identity plus additions. Reject unknown mandatory input and stale expected tip without changing either ref.

Prepare against the exact planning tip using the selected configuration. Inspect the proposal and commit only the required declaration and validated historical bindings on the copy's code branch. Preserve identity across trials. Permit only individually explained deviations. Predict again under committed authority. Apply on copies using the expected tip. Compare the predicted tree or documented deterministic content with both outputs. Verify the installed store, complete legacy ancestry, all story identities, history, parent and dependency edges, preserved attachments and effective issuance fences. Interrupt at publication, restart in a fresh process and independently reconcile before retry. Demonstrate a single result and byte-equivalent restoration of original files and refs in a fresh directory. Deliver the candidate manifest, replay instructions, recovery decision table and reviewed result. Any loss, unresolved required cutover item or unprotected reservation fails.

Apply the common controls in the accepted plan. No authority for live activation or subject operations. A hold leaves this story open.
