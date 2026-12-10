I'll re-review the revised C50 proof against the amended plan: bounded regression, collection split, and whether the one-time benchmark still leaves retainable release evidence. No files will be changed.

**PASS**

No outstanding findings. The bounded regression, the collection split, and the one-time benchmark receipt now match the amended plan.

**Exact case assertions.** `test_disjoint_sync_replays_after_stale_lease` still runs two real clones on one bare planning ref. Clone A’s production `sync.handle` is hooked in-process so B’s installed `aitm sync` can commit after the lease is prepared and before A’s push. The test requires `LeasedPushStatus.REJECTED` then `ACKNOWLEDGED`, one replay onto B’s tip, exactly two new commits, two unique completed operation records, and the exact bodies read back from clone B. The four conflict cases and four recovery cases still run. The CLI witness map names `integration/test_shared_store.py::test_disjoint_sync_replays_after_stale_lease`.

**Default versus explicit collection.** `packages/aitm-core/pyproject.toml` does not override `python_files`. `c50_release_benchmark.py` matches neither `test_*.py` nor `*_test.py`, so ordinary collection of `packages/aitm-core/tests` and the hosted Core shard collector omit it. The prescribed file path is what collects `test_c50_release_benchmark`. That test asserts 400 unique verified publications and the exact 50-line body for stories 16–23.

**Preserved auditability.** The receipt at `tmp_path/c50-release-result.json` now includes the release commit and tree, installed version, installed `RECORD` digest, installed CLI digest, platform, Python version, Git version, elapsed wall time, shared tip, all operation ids, and body digests. The prescribed `--basetemp` keeps that file for the run (pytest clears that directory only at the next start), and `find` locates it. `--junitxml` remains the separate pytest receipt.
