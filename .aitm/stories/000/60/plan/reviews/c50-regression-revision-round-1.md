I'll review the revised C50 change against the amended plan: exact assertions, default versus explicit collection, and whether the one-time benchmark stays auditable. No files or remotes will be changed.

**FAIL**

The bounded regression cases and the default-versus-explicit collection split match the amended plan. The one-time benchmark does not preserve the required release evidence.

**Exact case assertions: pass.** `test_disjoint_sync_replays_after_stale_lease` runs two real clones on one bare planning ref, lets clone B’s installed `aitm sync` commit after A has prepared its lease and before A’s push, and requires `LeasedPushStatus.REJECTED` then `ACKNOWLEDGED`. It checks one replay onto B’s tip, exactly two new commits, two unique completed operation records, and the exact bodies read back from clone B. The four conflict cases (`same`, `related`, `policy`, `authored`) and four recovery cases (`publication_ack`, `allocation`, `stale_action`, `repair`) still run, and the CLI witness map names `integration/test_shared_store.py::test_disjoint_sync_replays_after_stale_lease`.

**Default versus explicit collection: pass.** `packages/aitm-core/pyproject.toml` does not override `python_files`. `c50_release_benchmark.py` matches neither `test_*.py` nor `*_test.py`, so ordinary collection of `packages/aitm-core/tests` and the hosted Core shard collector omit it. The prescribed explicit file path is what collects `test_c50_release_benchmark`. That test asserts 400 unique verified publications and the exact 50-line body for stories 16–23.

**Preserved auditability: fail.** The only receipt is `tmp_path/c50-release-result.json`, which pytest deletes. It records elapsed time, the shared tip, operation ids, and body hashes. It does not record the release commit, tree, installed build identity, platform, or Git version. The prescribed `--junitxml=c50-release-benchmark.xml` does not carry the final shared-ref readback or those identity fields, so #72 cannot retain the required qualification evidence from this runner.
