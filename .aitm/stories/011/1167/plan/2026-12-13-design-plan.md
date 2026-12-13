Follow-up to [spike #1166](https://github.com/kburson/aitm/issues/1166). Core can reject a disappearing SQLite rollback journal while concurrent preparations share a ledger.

## Design

Use one shared sidecar check for the dispatch and capture-producer databases. Permit one fresh lstat for an otherwise valid owner-only regular rollback journal with zero links. Accept absence via the existing missing-sidecar behavior. Validate every property of the second result, holding on repeated zero links, unsafe metadata or other filesystem errors. Keep the database, WAL and shared-memory checks strict. Preserve transaction and recovery behavior. No journal mutation, new locks or publication.

## Verification plan

1. Drive the actual ledger and producer paths with deterministic metadata sequences in the existing unit suite. Confirm the baseline rejects disappearing journals. Check valid and unsafe replacements, initial unsafe metadata, repeated zero, lookup errors, database and non-journal boundaries.
2. Update only dispatch_ledger.py and test_hosted_dispatch_ledger.py. Run focused and guarded Core tests, Ruff, external-call checks, original concurrency stress, process compatibility and interrupted-write recovery against the candidate without the spike wrapper.
3. Deliver through a PR to trunk at ee85d95963b0599bf625da9b9a78dfa5d17ab614. Require current native admission, authenticated CI, trusted verification, independent source review, expected-head merge and verified delivery. Record sign-off and costs on planning. This does not change the already qualified Core wheel.

Estimate 2 agent-hours, size S.

## Acceptance details

Build a fresh wheel privately and install it in a separate disposable environment for focused verification. The earlier #72 wheel remains pinned, with the known intermittent failure. Do not replace it or represent this change as a new fully qualified release. Full private version promotion and general distribution remain outside this fix. Hosted wheel checks still apply.

Require zero holds in eight independent drivers of 1,000 fresh ledgers each on the reference Mac. Count real zero-link observations and immediate second reads using a passive lstat observer that never changes results. Require evidence that the path fired. If no opportunity occurs, retain the inconclusive sample and investigate before accepting. This bounded policy can still hold when a second observation is invalid. Use deterministic metadata tests for both paths in Linux and macOS CI, including DispatchHold on unexpected errors. The natural race evidence is macOS-only. Require four-process shared-ledger compatibility, original commitment recovery, interrupted transaction rollback and integrity_check.
