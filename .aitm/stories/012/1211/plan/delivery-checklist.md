# Delivery checklist for #1211

Attempt 1. Codex coordinator owns closure and integration. See [accepted scope and evidence](../../../011/1199/plan/acceptance.md). Each implementer signs after remote verification. Target trunk through a story PR. Require exact-head applicable CI and subsequent independent review.

- 2026-12-16T21:20:54.494Z **Planning** — Verified prerequisite delivery. Retain initial estimate for bounded implementation and controlled tests. Select eligible training examples from independently verified effort labels and freeze the population and holdout groups.
- 2026-12-16T21:20:56.239Z **Dev** — Dedicated metrics1211 actor in isolated codex/1211-metrics worktree from dff49a53ee15022f213ae160bc7c1841fce10970, separate PR to trunk. No native holds.

[Sanitized selection](selection.md). Verified original capture and manifest pins, installed adapter and history wheel, 1,709 archived records, 386 estimates and zero eligible pairs. 69 installed tests passed, including 27 new cases. Selector covered 174/175 statements and 71/72 branches. Ruff checks passed.
- 2026-12-16T22:17:02.089Z **Test** — [[Metrics 12] Exclude incompatible measurements from effort calibration](https://github.com/kburson/aitm/pull/1226) into trunk. Head `91229006a70bacfa013dd04bb7d312329c98d8b9`, tree `c2feaef89e5b45f14476f2539db18e9043eebb31`, base `083e544de584f0bddaca93f3b9c9e531a0060432`. Select eligible training examples from independently verified effort labels and freeze the population and holdout groups.
Updated on trunk after #1208 and #1209. All 69 history tests passed against installed pinned packages. Historical and synthetic evidence remain separate. No production estimator activation.
- 2026-12-16T22:22:34.125Z **Dev** — Hosted [inventory race](https://github.com/kburson/aitm/actions/runs/49918835678/job/153851705962) in test_native_inventory_rejects_raced_membership_and_replaced_inode. Same pre-existing Usage metadata inventory error as #1203. Isolated retry passed.
- 2026-12-16T22:22:37.745Z **Test** — Repeat the affected workflow on the unchanged revision. Retain original failure.
