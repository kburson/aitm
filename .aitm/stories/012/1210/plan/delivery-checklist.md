# Delivery checklist for #1210

Attempt 1. Codex coordinator owns closure and integration. See [accepted scope and evidence](../../../011/1199/plan/acceptance.md). Each implementer signs after remote verification. Target trunk through a story PR. Require exact-head applicable CI and subsequent independent review.

- 2026-12-16T22:24:15.242Z **Planning** — Verified prerequisite delivery. Retain initial estimate for bounded implementation and controlled tests. Compare independent observer arithmetic against pinned reports, controlled board and private viewer with explicit holds for missing live qualification evidence.
- 2026-12-16T22:24:17.971Z **Dev** — Dedicated metrics1210 actor in isolated codex/1210-metrics worktree from 083e544de584f0bddaca93f3b9c9e531a0060432, separate PR to trunk. No native holds.
- 2026-12-16T22:39:40.129Z **Test** — [[Metrics 11] Qualify capture and reporting on representative deliveries](https://github.com/kburson/aitm/pull/1227) into trunk. Head `38338f8a47bf45bc0687f0052d6da1a3de41a2e6`, tree `5bc178c7f0e935fb68183d11d0121e81f5ef9b53`, base `3c599d54ed2d3e126e676d466020821120fcbb9f`. Compare independent observer arithmetic against pinned reports, controlled board and private viewer with explicit holds for missing live qualification evidence.
[Qualification evidence](qualification.md). Live HOLD, zero authenticated scenarios. Controlled checks passed. 26 focused cases, 390/391 statements and 186/188 branches. All 4,738 Core unit tests passed on combined candidate. Coordinator repeated board and viewer parity on all four synthetic receipts. Source delivery alone cannot close the issue.
- 2026-12-16T22:52:26.161Z **In review** — Hosted validation passed. Tested merge `b6d79645f5d08402c3fa5d47830c4c0394c03ed5` from `3c599d54ed2d3e126e676d466020821120fcbb9f` and `38338f8a47bf45bc0687f0052d6da1a3de41a2e6`.

- [python-base, python, quality, file-checks, collect-evidence, aitm-ci](https://github.com/kburson/aitm/actions/runs/49923119928)
- [Core test plan, Core wheel / Core wheel artifact, Core wheel / Core installed wheel (linux), Core wheel / Core wheel qualification, Core tests (unit), Core tests (git-1), Core tests (git-2), Core tests (git-3), Core tests (git-4), Core Linux containment, Core Python](https://github.com/kburson/aitm/actions/runs/49923119924)
- [Core release candidate](https://github.com/kburson/aitm/actions/runs/49923119901)
- [agent-cost](https://github.com/kburson/aitm/actions/runs/49923119908)
- [github-provider](https://github.com/kburson/aitm/actions/runs/49923119895)
- [tia](https://github.com/kburson/aitm/actions/runs/49923119903)
- [history](https://github.com/kburson/aitm/actions/runs/49923120007)
- [viewer](https://github.com/kburson/aitm/actions/runs/49923119777)
- [Measure core coverage, Measure tooling coverage, Measure usage coverage, Collect full test inventory (linux), Integration cap and #1045 coverage floor](https://github.com/kburson/aitm/actions/runs/49923119800)
- [Core release checker fixtures](https://github.com/kburson/aitm/actions/runs/49923119836)

2026-12-16T22:56:30.457Z · [Independent Claude review](reviews/claude-38338f8a47bf.md) · [receipt](reviews/claude-38338f8a47bf.json) · **PASS** on `38338f8a47bf45bc0687f0052d6da1a3de41a2e6` by claude-sonnet-5-5. Direct off-platform assessment. Native GitHub approval absent. The coordinator separately verified hosted CI.

Replayed four pinned cases at the exact head and documented the extra nine direct measures, the manual adapter check and the equal-cutoff Cost coverage gap in [qualification](qualification.md). Live qualification remains HOLD.
- 2026-12-16T23:03:32.288Z **Dev** — Trunk 0edce47af26f6db957664cc97a36cd3062af9ca2 verified, post-merge checks passed and worker signed. Live qualification remains on HOLD pending authenticated deliveries. [Delivery record](../retro/delivery.md).

- 2026-12-17T15:04:46Z **Dev** · [Private capture checkpoint](operational-capture.md). Installed six wheels. Two live probes, four controlled runs, zero authenticated deliveries. Live HOLD.
- 2026-12-17T18:02:25.259Z **Done** · Private suite PASS on three independently signed deliveries and all five controls. All 76 comparisons matched. See #1210 plan/live.md. Signed off by coordinator. No live publication or estimator activation.
