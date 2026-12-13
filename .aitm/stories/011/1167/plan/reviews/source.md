[08:52:29]
**PASS** at HEAD b4cb2d913 (tree cbe26e49), with no blockers.

**Compliance**
- The change touches only `dispatch_ledger.py` and `test_hosted_dispatch_ledger.py`, as the plan requires.
- A shared `_check_sidecars` now serves both `_open` (dispatch database) and `producer_database` (capture database), so the two paths can't drift apart.
- Only `-journal` gets a recheck, and only after the first observation passes the kind, owner and mode checks and shows zero links. The second observation goes through the full `_owned` validation.
- A missing file on the recheck is treated as absent. A repeated zero link, a link count above 1, a symlink, a foreign owner, a public mode, or an error such as `PermissionError` raises `DispatchHold`. `_open` converts `OSError` to `DispatchHold`.
- `-wal`, `-shm` and the database file are unchanged and still strict.
- Nothing changes transactions, locks or recovery.

**Preservation of ordinary checks**
- The link-count rule is the same for non-directories. It now raises after the owner and mode checks instead of in the same condition, with a different message.
- Unsafe metadata on the first observation (`unsafe_zero`, or `linked` with 2 links) holds immediately with no recheck. The tests assert one lstat call in those cases.
- `wal`, `shm` and the database file with zero links hold with no recheck.

**Test coverage**
- 26 cases: 13 observation sequences, run for both the dispatch and capture paths. Both paths go through `producer_database`, which calls `_open`, so the dispatch sidecar check is exercised too.
- `inspect.call_count == len(observations)` pins the "once" semantics exactly.
- Trusted evidence shows 16 focused red failures on the baseline and 38 passing after the change.

**Acceptance**
- CI run attempt 2 passed all jobs, and `trusted.json` status is pass. Its tested merge commit has parents base and head, and the tree matches.
- The 8 × 1,000 macOS stress runs had zero failures, and every driver's `pending` count is 0. Real rechecks fired in 6 of the 8 drivers, 10 in total, so the path was exercised.
- The 500 shared-process rounds and the interrupted-write recovery passed. Guarded tests passed 4,338, with Ruff and the external-call guard clean.
- The initial CI failure was the Usage inventory test, which this diff doesn't touch. The full retry passed.

**Residual risks (non-blocking)**
- The recheck has a time-of-check/time-of-use gap, as the existing lstat checks already do. A journal that goes through zero links, absent, then recreated is accepted only if the recreated file passes full validation.
- Two drivers saw 0 rechecks, so the natural race evidence is thin: 10 observations, macOS only. The deterministic tests carry the Linux coverage.
- The unit test imports `os`, `stat`, `Path`, `SimpleNamespace` and `Mock` inside the function. That's a style nit.
- `reviewed_tree` is null in `trusted.json`. This review supplies it for the tree above.
