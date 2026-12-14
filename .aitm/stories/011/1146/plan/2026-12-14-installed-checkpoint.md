# #1146 installed read checkpoint, December 14

**Keep in Planning.** No candidate run met the [135 ms standalone checkpoint](2026-12-10-standalone-delivery-plan.md). The [M1 amendment](../../../004/491/plan/2026-12-10-approved-measured-read-gate.md) governs release regression testing. The [installed C52 harness](https://github.com/kburson/aitm/blob/ada55aa2f1f8e9b3a7afa0e5b45a637405e4ed21/packages/aitm-core/tests/performance/c52_performance_budgets.py#L27) sets M1 median read ceilings of 1200 ms for show, 1100 ms for list and 2200 ms for explain. The combined control and prototype medians fit these ceilings. Both miss the separate 135 ms checkpoint and historical 150 ms target. This experiment measures read-only explanation. The one-second mutating transition test is separate and was not run. There is no production or release change.

## Installed evidence

Trunk ada55aa2f1f8e9b3a7afa0e5b45a637405e4ed21. Native admission was clear. Locked CPython 3.13.9, native Apple M1 Max, macOS 26.6.2 and Git 2.42.1. Used separate non-editable wheels, isolated Git configuration, C49 LocalWalk on the C52 one-story backlog and bound development fixtures, and exact warm SQLite indexes. Independently resolved both planning trees with Git. Each timed subprocess ran the installed command with JSON output and real Git through process exit. After a diagnostic warmup, alternated order within five pairs per command. Full JSON matched after omitting only operation_id. [All wall samples, wheel identities, trees, phase observations and fault results](2026-12-14-installed-checkpoint.json).

| Command | Control median ms | Prototype median ms | Reduction | Fastest prototype ms |
| --- | ---: | ---: | ---: | ---: |
| Backlog show | 470.43 | 384.79 | 18.2% | 362.95 |
| Backlog list | 458.09 | 395.48 | 13.7% | 363.61 |
| Bound dev explain | 1231.23 | 870.08 | 29.3% | 777.62 |

Separate five-run consecutive series with full output equality gave median 520.19 ms for backlog to design (one guard) and 832.13 ms for dev to review (two guards). The results are small, host-specific samples. There is no speed guarantee.

## What changed in the disposable build

1. Selected fixed commands before managed registration using the ordinary Typer parser. This alone gave little consistent improvement. The first list median increased.
2. Moved immutable directive and workflow slot definitions outside provider and provisioning imports. Deferred the specific registration and delivery guards and rebuild-only reducer imports to their consumers. All guard calls used the existing evaluator.
3. Scoped positive ref spelling and immutable object observations to a single read repository. Kept native live ref lookups, ancestry checks, worktree observations and the ordinary refresh lane. Git starts fell from 22 to 19 for show and list and from 92 to 57 for the bound explanation. The earlier 39-start observation cannot stand in for this bound fixture.

Separate diagnostic runs used CPython monitoring. The numbers below include probe overhead and overlapping spans. They are outside the scored samples. On bound explain the trial entered the read handler at 248 ms. The query took 2.35 ms. Explanation module activation after query took about 148 ms. The evaluator took 276 ms. Across the entire invocation 286 schema completions took 93 ms and Git launches took 517 ms. Result assembly from directive return to emission took 0.24 ms, emission through CLI return took 0.22 ms and the exit hook to observed process termination took 39.68 ms. That last span includes diagnostic file output. Show and list entered the handler at about 221 and 217 ms respectively. Both startup and Git remain independent budget problems. Changing SQLite or rendering alone cannot close the gaps observed here.

## Checks and next decision

The initial explicit-refresh path bypassed the injected repository and the unit guard stopped a real subprocess. Restoring injection gave 103 passing C78, index and CLI dispatch tests. Two additional isolated scope tests passed. Installed comparisons matched for help, zero and absent story IDs, refresh, an anchor mismatch, malformed code ref, symbolic planning ref, corrupt index and missing index. No native ref validation was replaced by enumeration.

A delivery would still need an accepted target and source plan, a final movement fence and fallback equivalence under moved refs, relocated worktrees, disappearing objects, stale generations and policy changes, plus complete qualification and independent source review. The prototype is diagnostic only. Keep the standalone contract unless the owner changes it. For incremental delivery, propose an independently measured improvement on each of the three routes with complete payload parity and existing M1 regression gates. A resident worker would be a separate product decision.

## Verification notes

The bound read completed and correctly reported the refused dev-to-review transition with two unknown candidate-source observations, identical to the control. No transition was requested. A clean replay of the retained private prototype patch on the pinned source produced the same wheel SHA256.

Independent Grok evidence review initially flagged ambiguity about the release ceilings. The report now cites the owning C52 harness and separates the transition test. Recheck passed against the measured data and the owner amendment. This verdict covers evidence only.
