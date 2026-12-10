I'll review the tested merge read-only against the disjoint-race, conflict, recovery, and explicit-only benchmark requirements.

**PASS.** No material findings for the tested merge `6ba83fae761669bc1aa890efae26308baa2476eb` (tree `9bdc0671d53fe11b64c8608d4a928d8da5b053ff`).

The bounded regression in `packages/aitm-core/tests/integration/test_shared_store.py` matches the revised C50 split:

- The disjoint case is deterministic. Clone A uses the production `sync.handle` path. Clone B uses the installed CLI. B's sync is committed inside A's leased `_push`, after the lease is prepared and before that push is sent. The test requires `LeasedPushStatus.REJECTED` then `ACKNOWLEDGED`, one replay onto B's tip, exactly two new commits, two unique completed operation records, and the exact bodies read back from B.
- Conflict coverage is `same`, `related`, `policy`, and `authored`, including both retained bodies for the authored case.
- Recovery coverage is `publication_ack`, `allocation`, `stale_action`, and `repair`, using `SharedStoreFixture` fault hooks rather than new fault machinery.
- The CLI witness map names `integration/test_shared_store.py::test_disjoint_sync_replays_after_stale_lease` with the conflict and recovery tests. `run_shared_matrix(disposable_remotes) -> QualificationReport` is the composed contract.

`packages/aitm-core/tests/performance/c50_release_benchmark.py` is explicit-only. Its name does not match pytest's default `test_*.py` / `*_test.py` patterns, and `[tool.pytest.ini_options]` does not override `python_files`. Ordinary collection of `tests` and the hosted Core collection of `packages/aitm-core/tests` omit it. Passing that file path is what collects `test_c50_release_benchmark`. The test requires 400 unique verified publications, the exact 50-line body for stories 16–23, and writes `c50-release-result.json` with the release commit and tree, installed version, RECORD and CLI digests, elapsed time, platform, Python and Git versions, shared tip, every operation ID, and body digests. The junit receipt comes from the qualification command's `--junitxml`.
