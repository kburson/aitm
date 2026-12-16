# Delivery checklist for #1209

Attempt 1. Codex coordinator owns closure and integration. See [accepted scope and evidence](../../../011/1199/plan/acceptance.md). Each implementer signs after remote verification. Target trunk through a story PR. Require exact-head applicable CI and subsequent independent review.

- 2026-12-16T21:20:50.492Z **Planning** — Verified prerequisite delivery. Retain initial estimate for bounded implementation and controlled tests. Render a private metrics timeline from an authenticated report and show gaps, team effort and elapsed duration separately.
- 2026-12-16T21:20:52.712Z **Dev** — Dedicated metrics1209 actor in isolated codex/1209-metrics worktree from dff49a53ee15022f213ae160bc7c1841fce10970, separate PR to trunk. No native holds.
- 2026-12-16T21:41:00.294Z **Test** — [[Metrics 10] Show elapsed time, agent activity and cost in the local viewer](https://github.com/kburson/aitm/pull/1225) into trunk. Head `f7003a8304269434d4b96d4127ae66301f5bafbc`, tree `40744140ba3431218cc0730be4fad836878cac3c`, base `dff49a53ee15022f213ae160bc7c1841fce10970`. Render a private metrics timeline from an authenticated report and show gaps, team effort and elapsed duration separately.
54 current Core viewer tests and 51 installed tests plus 21 subtests passed. Reader covered every statement and branch. 22 web tests passed and repeat builds matched. Worker compared 113 measures across four private synthetic reports. Coordinator verified historical preview and keyboard demo in Chrome using installed wheels and the pinned Node version.
- 2026-12-16T21:42:22.885Z **Dev** — Hosted [file checks](https://github.com/kburson/aitm/actions/runs/49911770939/job/153826628433) flagged three direct filesystem calls in metrics_read.attach. Use the established filesystem boundary.

Correction 642605b7e routes all three inputs through Core regular non-symlink reads. Local guard, tracked files, 57 current-Core tests, 51 installed tests, 22 web tests, build and historical plus demo Chrome smoke checks passed.
- 2026-12-16T22:00:08.699Z **Test** — Replacement [PR #1225](https://github.com/kburson/aitm/pull/1225) into trunk. Head `942ad693c30a326658ab21711801d0b14da7e829`, tree `4446757abc6d79c30d254b890487059b69c16496`, base `14c714efeba50eeb256dec5bb2438f13650aaa7c`. Merged updated trunk after #1208. Coordinator reran 57 viewer tests plus Chrome keyboard and historical preview smoke. File reads now use Core regular non-symlink checks.
- 2026-12-16T22:12:58.866Z **In review** — Hosted validation passed. Tested merge `13feac7ec65de07f3dab2136d669985d081b8ebc` from `14c714efeba50eeb256dec5bb2438f13650aaa7c` and `942ad693c30a326658ab21711801d0b14da7e829`.

- [python-base, python, quality, file-checks, collect-evidence, aitm-ci](https://github.com/kburson/aitm/actions/runs/49915479453)
- [Core test plan, Core wheel / Core wheel artifact, Core wheel / Core installed wheel (linux), Core wheel / Core wheel qualification, Core tests (unit), Core tests (git-1), Core tests (git-2), Core tests (git-3), Core tests (git-4), Core Linux containment, Core Python](https://github.com/kburson/aitm/actions/runs/49915479556)
- [Core release candidate](https://github.com/kburson/aitm/actions/runs/49915479382)
- [agent-cost](https://github.com/kburson/aitm/actions/runs/49915479439)
- [github-provider](https://github.com/kburson/aitm/actions/runs/49915479391)
- [tia](https://github.com/kburson/aitm/actions/runs/49915479502)
- [history](https://github.com/kburson/aitm/actions/runs/49915479303)
- [viewer](https://github.com/kburson/aitm/actions/runs/49915479489)
- [Measure core coverage, Measure tooling coverage, Measure usage coverage, Collect full test inventory (linux), Integration cap and #1045 coverage floor](https://github.com/kburson/aitm/actions/runs/49915479519)
- [Core release checker fixtures](https://github.com/kburson/aitm/actions/runs/49915479681)

2026-12-16T22:15:54.631Z · [Independent Claude review](reviews/claude-942ad693c30a.md) · [receipt](reviews/claude-942ad693c30a.json) · **PASS** on `942ad693c30a326658ab21711801d0b14da7e829` by claude-sonnet-5-5. Direct off-platform assessment. Native GitHub approval absent. The coordinator separately verified hosted CI.

The reader accepted all four Core-produced synthetic fixtures and matched 113 measures. Shared contributions appear as scoped measures. The time axis uses evidenced intervals only and has no dedicated shared lane. Confirm the shared-batch display at #1210 before live use.
- 2026-12-16T22:24:03.259Z **Done** — Trunk 083e544de584f0bddaca93f3b9c9e531a0060432 verified, post-merge checks passed and worker signed. Issue closure 2026-12-16T22:23:58Z. [Delivery record](../retro/delivery.md).
