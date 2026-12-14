## Private TIA delivery · #492

Delivered #515, #516, #517 and #518 through one reviewed tree. The private TIA 0.1.0 release includes a pinned evidence selector and advisory command for Core 0.1.0. No public upload or change to required verification.

[Linked PR #1173](https://github.com/kburson/aitm/pull/1173) · [Landing](https://github.com/kburson/aitm/commit/ada55aa2f1f8e9b3a7afa0e5b45a637405e4ed21) · [Private wheel CI](https://github.com/kburson/aitm/actions/runs/49294149397) · [Evidence](https://github.com/kburson/aitm/tree/planning/.aitm/stories/004/492/retro)

## Agent Cost

| Agent and scope | Cached input tokens | New input tokens | Output tokens | Verified billed USD |
| --- | ---: | ---: | ---: | --- |
| Codex · shared implementation and delivery | Unknown | Unknown | Unknown | Unknown |
| Grok · design and amendment | Unknown | Unknown | Unknown | Unknown |
| Grok 4.7 Build Fast · SAR | 10,112 | 21,883 | 30,667 | Unknown |
| Grok 4.7 Build Fast · XPR | 9,344 | 23,671 | 47,848 | Unknown |
| Known review subtotal | 19,456 | 45,554 | 78,515 | Unknown |

Usage from the two source review CLI results. Their reported costs are estimates. No verified billing or per-child allocation is available.
Provider-reported USD estimates were 0.15832032 for SAR and 0.23058936 for XPR. Each result has one turn and reports new input and cache reads separately.

## Retrospective and sign-off

Codex, attempt 1, December 14 2026. Delivered with high confidence within the reviewed scope. Verified reviewed head 979e2f4ace760a355fff89dbdff94b6c66c71dd9 and tree ff9edee13c716b2bb66406ac76f5084241452d95 on trunk at ada55aa2f1f8e9b3a7afa0e5b45a637405e4ed21. The private wheel matched on two hosts. The first design review exposed a missing independent publication step. Keep artifact promotion explicit in release plans. The replay tests selection from supplied evidence. It does not rerun historical discovery. Active implementation time and billed cost remain unknown.

Signed by Codex as implementer and closure owner after delivery verification.

GitHub closed as Completed at 2026-12-14T14:41:31Z. Verified Project 24 Done, Delivered, Linked PR and Agent Cost.
