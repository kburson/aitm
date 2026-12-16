# Delivery checklist for #1201

Attempt 1. Codex coordinator owns closure and integration. See [accepted scope and evidence](../../../011/1199/plan/acceptance.md). Each implementer signs after remote verification. Target trunk through a story PR. Require exact-head applicable CI and subsequent independent review.

- 2026-12-16T16:06:55.878Z **Planning** — Verified #1200 on trunk. Retain 4 implementation agent-hours for Core intervals and scope reducers. Separate Codex owner metrics1201. Parallel with sibling, no shared edits.
- 2026-12-16T16:06:57.963Z **Dev** — Isolated codex/1201-metrics from trunk 8d3c1f322ab745d3722d93552fe0c1c84eab9b39 targeting trunk. Clean baseline 4510 Core units passed. Admission clear. CI then independent review required.
- 2026-12-16T16:14:33.443Z **Test** — [[Metrics 02] Calculate epic elapsed time and cumulative effort independently](https://github.com/kburson/aitm/pull/1217) into trunk. Head `8ee6160681f50126f19c40d93ad533baec58d257`, tree `a4fb493789eed1f83bbc4136a963dc914d394283`, base `8d3c1f322ab745d3722d93552fe0c1c84eab9b39`. Compute delivery from each story’s accepted boundaries and disjoint exclusions. Union intervals per independent actor before adding effort. Preserve separate elapsed and engagement measures with partial coverage when the evidence is insufficient.

Local red to green. 32 focused cases and 4,542 Core unit tests passed. New modules covered 377/378 lines and 215/218 branches. Ruff check and format passed. The coordinator compared 1,000 seeded cases to a separate integer-set oracle. 119 balanced and 881 parking conflicts correctly held. Legacy arithmetic used a fixture.

Parallel sample from 16:07:18.296 through 16:14:04.740 UTC. The #1201 and #1202 workers accumulated 758,415 ms in 405,166 ms of union engagement, leaving 353,249 ms of overlap. Excludes the coordinator and tool waits. See the [epic ledger](../../../011/1199/plan/activity.md).
- 2026-12-16T16:36:58.528Z **Test** — Replacement [PR #1217](https://github.com/kburson/aitm/pull/1217) into trunk. Head `5c4e61783d6a23272b3f26b4a3c3de51c4881864`, tree `096c5684f47aa7fca067b68b9841d302787705b2`, base `436d24b9654fdb31e9bde24e63720e7949013f7a`. Integrated #1216 while #1202 addresses review. Reran Core units and seeded oracle on the refreshed candidate.
- 2026-12-16T16:46:36.843Z **In review** — Hosted validation passed. Tested merge `e693a3c94545980d33e2321b4d3645ad233055d0` from `436d24b9654fdb31e9bde24e63720e7949013f7a` and `5c4e61783d6a23272b3f26b4a3c3de51c4881864`.

- [python-base, python, quality, file-checks, collect-evidence, aitm-ci](https://github.com/kburson/aitm/actions/runs/49848311017)
- [Core test plan, Core wheel / Core wheel artifact, Core wheel / Core installed wheel (linux), Core wheel / Core wheel qualification, Core tests (unit), Core tests (git-1), Core tests (git-2), Core tests (git-3), Core tests (git-4), Core Linux containment, Core Python](https://github.com/kburson/aitm/actions/runs/49848310695)
- [Core release candidate](https://github.com/kburson/aitm/actions/runs/49848310527)
- [agent-cost](https://github.com/kburson/aitm/actions/runs/49848310567)
- [github-provider](https://github.com/kburson/aitm/actions/runs/49848310545)
- [tia](https://github.com/kburson/aitm/actions/runs/49848310705)
- [history](https://github.com/kburson/aitm/actions/runs/49848310691)
- [viewer](https://github.com/kburson/aitm/actions/runs/49848310576)
- [Measure core coverage, Measure tooling coverage, Measure usage coverage, Collect full test inventory (linux), Integration cap and #1045 coverage floor](https://github.com/kburson/aitm/actions/runs/49848310591)
- [Core release checker fixtures](https://github.com/kburson/aitm/actions/runs/49848310624)

2026-12-16T16:52:25.977Z · [Independent Claude review](reviews/claude-5c4e61783d6a.md) · [receipt](reviews/claude-5c4e61783d6a.json) · **FAIL** on `5c4e61783d6a23272b3f26b4a3c3de51c4881864` by claude-sonnet-5-5. Direct off-platform assessment. Native GitHub approval absent. The coordinator separately verified hosted CI.

- 2026-12-16T16:52:32.541Z **Dev** — Resolve plan-bound host evidence and add an executable legacy comparison.

Correction 39e916e80 accepts unstamped plan-bound host receipts and still requires worker assignment on actor events. The coordinator independently executed v1 project_delivery and compared its full wire output to the captured six-child fixture. It produced 25,980,000 ms Actual for a 4,330,000 ms calendar span. The new Core test verifies a single 4,330,000 ms root window. It exercises root engagement around child work, independent clock dimensions, partial subtotals and explicit shared-allocation gaps. Both synthetic host-only traces preserve unknown effort. The 1,000-case oracle passed again. The worker ran 39 focused tests, 4,549 Core unit tests and Ruff, covering 421/423 statements and 231/236 branches.
- 2026-12-16T17:12:42.409Z **Test** — Replacement [PR #1217](https://github.com/kburson/aitm/pull/1217) into trunk. Head `63b16e15c18470d1b624ab2c7eefbc787bc8ae18`, tree `966ccb5b52ec357d9e1beffa320a3e26370e8ddd`, base `038a875c433607beea835d96415065338cade132`. Integrated #1202 from trunk, reran Core units and seeded oracle and verified actorless host receipt interoperability with Usage.
- 2026-12-16T17:27:30.424Z **In review** — Hosted validation passed. Tested merge `16866cefa0987682b61a7def13fa7fd68029871b` from `038a875c433607beea835d96415065338cade132` and `63b16e15c18470d1b624ab2c7eefbc787bc8ae18`.

- [python-base, python, quality, file-checks, collect-evidence, aitm-ci](https://github.com/kburson/aitm/actions/runs/49856097723)
- [Core test plan, Core wheel / Core wheel artifact, Core wheel / Core installed wheel (linux), Core wheel / Core wheel qualification, Core tests (unit), Core tests (git-1), Core tests (git-2), Core tests (git-3), Core tests (git-4), Core Linux containment, Core Python](https://github.com/kburson/aitm/actions/runs/49856097797)
- [Core release candidate](https://github.com/kburson/aitm/actions/runs/49856097663)
- [agent-cost](https://github.com/kburson/aitm/actions/runs/49856097735)
- [github-provider](https://github.com/kburson/aitm/actions/runs/49856097815)
- [tia](https://github.com/kburson/aitm/actions/runs/49856097635)
- [history](https://github.com/kburson/aitm/actions/runs/49856097658)
- [viewer](https://github.com/kburson/aitm/actions/runs/49856097782)
- [Measure core coverage, Measure tooling coverage, Measure usage coverage, Collect full test inventory (linux), Integration cap and #1045 coverage floor](https://github.com/kburson/aitm/actions/runs/49856097578)
- [Core release checker fixtures](https://github.com/kburson/aitm/actions/runs/49856097701)

2026-12-16T17:33:35.663Z · [Independent Claude review](reviews/claude-63b16e15c184.md) · [receipt](reviews/claude-63b16e15c184.json) · **PASS** on `63b16e15c18470d1b624ab2c7eefbc787bc8ae18` by claude-sonnet-5-5. Direct off-platform assessment. Native GitHub approval absent. The coordinator separately verified hosted CI.

[Reproduction scripts for the oracle and v1 replay](reproduction.md)
- 2026-12-16T17:41:57.518Z **Done** — Trunk cf36a1947a35a6170ce10829436348cdbac5a610 verified, post-merge checks passed and worker signed. Issue closure 2026-12-16T17:41:52Z. [Delivery record](../retro/delivery.md).
