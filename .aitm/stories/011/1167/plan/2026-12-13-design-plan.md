Follow-up to [spike #1166](https://github.com/kburson/aitm/issues/1166). Core can reject a disappearing SQLite rollback journal while concurrent preparations share a ledger.

## Design

Use one shared sidecar check for the dispatch and capture-producer databases. Permit one fresh lstat for an otherwise valid owner-only regular rollback journal with zero links. Accept absence via the existing missing-sidecar behavior. Validate every property of the second result, holding on repeated zero links, unsafe metadata or other filesystem errors. Keep the database, WAL and shared-memory checks strict. Preserve transaction and recovery behavior. No journal mutation, new locks or publication.

## Verification plan

1. Drive the actual ledger and producer paths with deterministic metadata sequences in the existing unit suite. Confirm the baseline rejects disappearing journals. Check valid and unsafe replacements, initial unsafe metadata, repeated zero, lookup errors, database and non-journal boundaries.
2. Update only dispatch_ledger.py and test_hosted_dispatch_ledger.py. Run focused and guarded Core tests, Ruff, external-call checks, original concurrency stress, process compatibility and interrupted-write recovery against the candidate without the spike wrapper.
3. Deliver through a PR to trunk at ee85d95963b0599bf625da9b9a78dfa5d17ab614. Require current native admission, authenticated CI, trusted verification, independent source review, expected-head merge and verified delivery. Record sign-off and costs on planning. This does not change the already qualified Core wheel.

Estimate 2 agent-hours, size S.
