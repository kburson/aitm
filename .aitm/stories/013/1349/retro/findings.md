# #1349 · The local lifecycle works with an operator

The integrated private Core installation passed test_complete_cli_walk with the default local test profile. A synthetic story went from draft through Backlog, Design, Refine, Ready for Plan, Plan, Dev, Review and Done. The receipt identified Delivered, the attempt closed and the session ended. The restarted sign-off returned the same operation. A separate installed show reported Done.

## Reproduction and boundaries

1. Use the private interpreter and console script for trunk f4c112179. Load the integration test fixtures and pytest support from the matching checkout while resolving aitm_core from installed site-packages. Use an empty temporary directory, isolated Git configuration, local Git transports and UV_OFFLINE=1.
2. Run the default case from packages/aitm-core/tests/integration/test_core_walk.py with the supplied c11 policy fixture. Retain qualification.json and inspect the real temporary Git event stream. Check the source, captured-export verification, delivery mapping, terminal outcome and operation on restart.
3. Observe the pending core.backlog.project in the sign-off receipt. On this local-only repository with no remote, run actions retry twice using the exact story, origin operation, owner, action and versions from the record. Both calls returned projection:local-no-op. The first added one completion event and the second left the planning tip unchanged.

## What the operator still supplied

The harness committed policy, created authored documents, supplied synthetic review bundles and source-review identity, orchestrated commands and used Git for the integration merge. The fixture verified a dependency-free checker. It permits preparation in policy even though offline mode was requested. This is not a cold-cache, deny-network qualification, a real independent review, a hosted PR or CI test, or a repeat of the separate packaged 14-guard profile. The local result proves neither real GitHub projection nor automatic accounting.

## Decision

Exercise one bounded internal task with genuine author and reviewer inputs and our exact verification command before considering broad automation. Keep manual integration visible. Inspect queued actions independently of terminal state.

[Shared evidence and cost](../../1350/retro/execution.md)
