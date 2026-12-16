# Delivery checklist for #1208

Attempt 1. Codex coordinator owns closure and integration. See [accepted scope and evidence](../../../011/1199/plan/acceptance.md). Each implementer signs after remote verification. Target trunk through a story PR. Require exact-head applicable CI and subsequent independent review.

- 2026-12-16T21:20:45.039Z **Planning** — Verified prerequisite delivery. Retain initial estimate for bounded implementation and controlled tests. Publish controlled v2 delivery, effort and cost projections with exclusive ownership, safe rollback and independent readback.
- 2026-12-16T21:20:48.711Z **Dev** — Dedicated metrics1208 actor in isolated codex/1208-metrics worktree from dff49a53ee15022f213ae160bc7c1841fce10970, separate PR to trunk. No native holds.
- 2026-12-16T21:26:17.068Z **Test** — [[Metrics 09] Project delivery hours and agent effort to the backlog](https://github.com/kburson/aitm/pull/1224) into trunk. Head `e28386f461e24577fcb4d6e74d1b13e1c78bd9c9`, tree `9b17b808ae2b9facce18e4346b542132cffa92a1`, base `dff49a53ee15022f213ae160bc7c1841fce10970`. Publish controlled v2 delivery, effort and cost projections with exclusive ownership, safe rollback and independent readback.
[Mapping and controlled reconciliation](projection.md). 101 source tests and separate dashboard suite of 137 tests plus 103 subtests passed. Installed legacy 66 cases plus explicit unsupported check and 24 candidate cases passed. Projection coverage 144/144 statements and 54/54 branches. Ruff passed. Controlled simulated restarts only.
- 2026-12-16T21:38:07.074Z **In review** — Hosted validation passed. Tested merge `efc22088a689a892f62d1aaa8c037c1fa49602e0` from `dff49a53ee15022f213ae160bc7c1841fce10970` and `e28386f461e24577fcb4d6e74d1b13e1c78bd9c9`.

- [python-base, python, quality, file-checks, collect-evidence, aitm-ci](https://github.com/kburson/aitm/actions/runs/49908869989)
- [Core test plan, Core wheel / Core wheel artifact, Core wheel / Core installed wheel (linux), Core wheel / Core wheel qualification, Core tests (unit), Core tests (git-1), Core tests (git-2), Core tests (git-3), Core tests (git-4), Core Linux containment, Core Python](https://github.com/kburson/aitm/actions/runs/49908870091)
- [Core release candidate](https://github.com/kburson/aitm/actions/runs/49908870098)
- [agent-cost](https://github.com/kburson/aitm/actions/runs/49908870071)
- [github-provider](https://github.com/kburson/aitm/actions/runs/49908869975)
- [tia](https://github.com/kburson/aitm/actions/runs/49908870013)
- [history](https://github.com/kburson/aitm/actions/runs/49908870025)
- [viewer](https://github.com/kburson/aitm/actions/runs/49908870005)
- [Measure core coverage, Measure tooling coverage, Measure usage coverage, Collect full test inventory (linux), Integration cap and #1045 coverage floor](https://github.com/kburson/aitm/actions/runs/49908869944)
- [Core release checker fixtures](https://github.com/kburson/aitm/actions/runs/49908870928)

2026-12-16T21:40:14.784Z · [Independent Claude review](reviews/claude-e28386f461e2.md) · [receipt](reviews/claude-e28386f461e2.json) · **FAIL** on `e28386f461e24577fcb4d6e74d1b13e1c78bd9c9` by claude-sonnet-5-5. Direct off-platform assessment. Native GitHub approval absent. The coordinator separately verified hosted CI.

- 2026-12-16T21:40:21.721Z **Dev** — Resolve rollback of a step-zero intent and billed cutoff validity. Preserve independent pinned evidence and test recovery.
- 2026-12-16T21:42:54.816Z **Test** — Replacement [PR #1224](https://github.com/kburson/aitm/pull/1224) into trunk. Head `7de9db0d3d85e15f19cc35280453e6ca91566416`, tree `1613d197b2c2cae2c80ca8cd1b004c6be2975b06`, base `dff49a53ee15022f213ae160bc7c1841fce10970`. Reproduced and corrected both review findings. Rollback now releases the initial intent, mismatched bill cutoffs stay blank, equal-cutoff bills publish. Simulated interruption at each forward and reverse step through republish. 108 source tests, 66 installed legacy and 31 v2 tests passed. Projection coverage 156/156 statements and 58/58 branches. Updated mapping and readback evidence.

Verified [installed provider on candidate Core](https://github.com/kburson/aitm/actions/runs/49912136242/job/153827924561) on 7de9db0d3d85e15f19cc35280453e6ca91566416. The named candidate Core metrics step passed.
- 2026-12-16T21:55:43.503Z **In review** — Hosted validation passed. Tested merge `d51cebbcdac4363a137764df343fd1e4b382e14b` from `dff49a53ee15022f213ae160bc7c1841fce10970` and `7de9db0d3d85e15f19cc35280453e6ca91566416`.

- [python-base, python, quality, file-checks, collect-evidence, aitm-ci](https://github.com/kburson/aitm/actions/runs/49912136351)
- [Core test plan, Core wheel / Core wheel artifact, Core wheel / Core installed wheel (linux), Core wheel / Core wheel qualification, Core tests (unit), Core tests (git-1), Core tests (git-2), Core tests (git-3), Core tests (git-4), Core Linux containment, Core Python](https://github.com/kburson/aitm/actions/runs/49912136942)
- [Core release candidate](https://github.com/kburson/aitm/actions/runs/49912136283)
- [agent-cost](https://github.com/kburson/aitm/actions/runs/49912137552)
- [github-provider](https://github.com/kburson/aitm/actions/runs/49912136242)
- [tia](https://github.com/kburson/aitm/actions/runs/49912136130)
- [history](https://github.com/kburson/aitm/actions/runs/49912136616)
- [viewer](https://github.com/kburson/aitm/actions/runs/49912137179)
- [Measure core coverage, Measure tooling coverage, Measure usage coverage, Collect full test inventory (linux), Integration cap and #1045 coverage floor](https://github.com/kburson/aitm/actions/runs/49912136487)
- [Core release checker fixtures](https://github.com/kburson/aitm/actions/runs/49912137159)

2026-12-16T21:59:08.652Z · [Independent Claude review](reviews/claude-7de9db0d3d85.md) · [receipt](reviews/claude-7de9db0d3d85.json) · **PASS** on `7de9db0d3d85e15f19cc35280453e6ca91566416` by claude-sonnet-5-5. Direct off-platform assessment. Native GitHub approval absent. The coordinator separately verified hosted CI.

Controlled projection only. Missing predecessor publications and authority changes require reconciliation. No hosted writer activation.
- 2026-12-16T22:06:03.052Z **Done** — Trunk 14c714efeba50eeb256dec5bb2438f13650aaa7c verified, post-merge checks passed and worker signed. Issue closure 2026-12-16T22:05:57Z. [Delivery record](../retro/delivery.md).
