## 2026-12-16 · #1205 implementation retrospective and signoff

**Agent** Codex worker `metrics1205`, implementation owner for #1205.
**Attempt** 1, delivered through [PR #1221](https://github.com/kburson/aitm/pull/1221).
**Verdict** PASS with high confidence for shared work allocation and its Core reduction path.

I verified that trunk merge `bc5d3d5051a6e69ecedca0252e08edb96a7c7ac7` at 18:34:40 UTC joins base `7b38980b7d39aea278f59d60becf2874c8524a04` and reviewed head `bd2182ffc2de90a8b230c8a42c3eef99c5de36af`. Both candidate and merge have tree `2ead902ac38d0bbc070b8287ff1f767b7e3922a1` and their diff is empty. I read the independent Claude Sonnet 5.5 PASS and the exact-head hosted rollup of 29 successes and five skips. The source review is separate from CI and native GitHub approval.

### Outcome and evidence

The implementation follows design section C and the accepted #1205 plan. It resolves original occurrences before assigning shared work to the narrowest common owner in the effective tree. Consumer references carry no extra charge. An explicit partition must match independent approval, cover the entire interval and conserve tokens and amounts by basis, currency and rate pin. The coordinator authorized a narrow reducer change so assignment checks still use original evidence and child projections carry allocation gaps.

The six-child example retains one reviewer hour and two distinct billed CI attempts after replay. Unattended CI contributes no effort. Unsupported division leaves the parent hour intact and the affected children without verified effort, even with independent clocks and observed activity. Late evidence preserves the original record. The candidate passed 263 metrics tests including 24 new cases and all 4,609 isolated Core unit tests. The allocator covered 150/150 statements and 76/76 branches. The reducer covered 394/396 statements and 216/220 branches. Core Ruff and formatting passed.

### Misses and lessons

Initial tests exposed missing checks for truncated activity, mismatched roster ownership and exclusive assignments moving to a different scope. An early correction also marked unrelated workers uncertain. I limited those disputes to affected assignments and tested a later nonoverlapping assignment by the same actor. Future changes should compare the original roster against the complete engagement inventory before projection and retest exclusivity after ownership changes.

For #1207, the host must authenticate plans, rosters, occurrence joins and split approvals independently. Supply original joined contributions and revision-keyed rosters to the reducer. Never replay allocated slices as receipts. This signoff excludes live capture, billing verification, publication and epic qualification.

### Partial timing and limitations

All times are UTC on 2026-12-16. Pickup was observed at 18:00:10, commit and handoff at 18:05:39 and full unit confirmation at 18:05:57. The implementation window includes passive waits around 18:05:08–18:05:26 and 18:05:46–18:05:57. From 18:06:13 until signoff verification at 18:37:04 I primarily awaited the broader suite with intermittent status checks. That local package run began around 18:03:34 before the final exclusivity refinement. It progressed through the installed hosted rework test and was still running the CLI and MCP replay scenario at signoff. I claim no complete local integration result for the delivered candidate. These observations do not establish continuous engagement or exact agent-hours. Independent review and unattended validation are separate from my effort.
