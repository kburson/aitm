# Delivery checklist for #1211

Attempt 1. Codex coordinator owns closure and integration. See [accepted scope and evidence](../../../011/1199/plan/acceptance.md). Each implementer signs after remote verification. Target trunk through a story PR. Require exact-head applicable CI and subsequent independent review.

- 2026-12-16T21:20:54.494Z **Planning** — Verified prerequisite delivery. Retain initial estimate for bounded implementation and controlled tests. Select eligible training examples from independently verified effort labels and freeze the population and holdout groups.
- 2026-12-16T21:20:56.239Z **Dev** — Dedicated metrics1211 actor in isolated codex/1211-metrics worktree from dff49a53ee15022f213ae160bc7c1841fce10970, separate PR to trunk. No native holds.

[Sanitized selection](selection.md). Verified original capture and manifest pins, installed adapter and history wheel, 1,709 archived records, 386 estimates and zero eligible pairs. 69 installed tests passed, including 27 new cases. Selector covered 174/175 statements and 71/72 branches. Ruff checks passed.
- 2026-12-16T22:17:02.089Z **Test** — [[Metrics 12] Exclude incompatible measurements from effort calibration](https://github.com/kburson/aitm/pull/1226) into trunk. Head `91229006a70bacfa013dd04bb7d312329c98d8b9`, tree `c2feaef89e5b45f14476f2539db18e9043eebb31`, base `083e544de584f0bddaca93f3b9c9e531a0060432`. Select eligible training examples from independently verified effort labels and freeze the population and holdout groups.
Updated on trunk after #1208 and #1209. All 69 history tests passed against installed pinned packages. Historical and synthetic evidence remain separate. No production estimator activation.
- 2026-12-16T22:22:34.125Z **Dev** — Hosted [inventory race](https://github.com/kburson/aitm/actions/runs/49918835678/job/153851705962) in test_native_inventory_rejects_raced_membership_and_replaced_inode. Same pre-existing Usage metadata inventory error as #1203. Isolated retry passed.
- 2026-12-16T22:22:37.745Z **Test** — Repeat the affected workflow on the unchanged revision. Retain original failure.
- 2026-12-16T22:31:16.653Z **In review** — Hosted validation passed. Tested merge `88dda22dfad605cfde000a2d014c060564e900ee` from `083e544de584f0bddaca93f3b9c9e531a0060432` and `91229006a70bacfa013dd04bb7d312329c98d8b9`.

- [python-base, python, quality, file-checks, collect-evidence, aitm-ci](https://github.com/kburson/aitm/actions/runs/49918835842)
- [Core test plan, Core wheel / Core wheel artifact, Core wheel / Core installed wheel (linux), Core wheel / Core wheel qualification, Core tests (unit), Core tests (git-1), Core tests (git-2), Core tests (git-3), Core tests (git-4), Core Linux containment, Core Python](https://github.com/kburson/aitm/actions/runs/49918835897)
- [Core release candidate](https://github.com/kburson/aitm/actions/runs/49918835701)
- [agent-cost](https://github.com/kburson/aitm/actions/runs/49918835699)
- [github-provider](https://github.com/kburson/aitm/actions/runs/49918835642)
- [tia](https://github.com/kburson/aitm/actions/runs/49918835624)
- [history](https://github.com/kburson/aitm/actions/runs/49918835629)
- [viewer](https://github.com/kburson/aitm/actions/runs/49918835669)
- [Measure core coverage, Measure tooling coverage, Measure usage coverage, Collect full test inventory (linux), Integration cap and #1045 coverage floor](https://github.com/kburson/aitm/actions/runs/49918835678)
- [Core release checker fixtures](https://github.com/kburson/aitm/actions/runs/49918835832)

2026-12-16T22:34:15.022Z · [Independent Claude review](reviews/claude-91229006a70b.md) · [receipt](reviews/claude-91229006a70b.json) · **PASS** on `91229006a70bacfa013dd04bb7d312329c98d8b9` by claude-sonnet-5-5. Direct off-platform assessment. Native GitHub approval absent. The coordinator separately verified hosted CI.

Historical schema Date enforces whole-second UTC ending in Z. The pinned #522 cutoff is 2026-12-15T12:56:55Z. The fractional or local timestamp caveat cannot apply to this schema. Preserve conservative shared actor grouping and keep #523 blocked.
- 2026-12-16T22:42:12.251Z **Done** — Trunk 3c599d54ed2d3e126e676d466020821120fcbb9f verified, post-merge checks passed and worker signed. Issue closure 2026-12-16T22:42:07Z. [Delivery record](../retro/delivery.md).
