# EP22 read-path replan after the feasibility miss

Historical scope for the read optimization. The [current release gate](2026-12-10-approved-measured-read-gate.md) supersedes the 150 ms release rule and #1146 dependencies.

The [#1146 checkpoint](../../../011/1146/plan/2026-12-10-feasibility.md) ruled out the tested bounded approach. The provisional timings missed with the selected-route and immutable-read prototype even on the one-story corpus. Shipping the prototype would leave the accepted release gate unsatisfied.

A wider feasibility scope would compare two parts against the same installed payload and exact source. First, prototype an observable single-invocation Git read context for the anchored code and planning refs. Measure batch object reads, reuse only validated immutable results tied to the repository and selected Git, and preserve live ref observations at their required boundaries. Second, prototype demand-driven startup for fixed reads and a separately loaded guard evaluation path that retains all current explanation fields. Time each part alone and together against the 135 ms provisional checkpoint with real Git. Verify stale, relocated or missing worktree state, symbolic and moved refs, unknown/pending guards, and corrupted or stale index entries. Include the guarded unit suite and the hosted CI inventory in any proposed source plan.

This spans the CLI, committed-policy resolution, and store interfaces beyond the reviewed bounded leaf. No estimate for delivery is asserted until the two-part experiment shows a credible timing margin and exact correctness. The 150 ms installed reads, 1-second local transition, 10-second laptop suite, complete guarded suite on every host, and release qualification remain required. The owner decision is whether to expand the Core read-path scope before commissioning this work.

## Approved feasibility scope

Kendrick approved this broader feasibility work on December 10, 2026. The prototype may cross CLI, committed policy, and native Git read interfaces in disposable source. Retain the 150 ms installed delivery gate, the eight-worker 10-second laptop gate, complete guarded unit runs on every host, and qualification of the exact released wheel. Compare the complete installed result with the control on the same committed fixture and retain actual Git observations. A candidate source plan still needs reviewed correctness and qualification before production changes enter Develop.
