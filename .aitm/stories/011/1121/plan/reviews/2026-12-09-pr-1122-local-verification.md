## #1121 exact locked candidate verification

Frozen candidate `964a2b484a9d707794600e5030f1b9f3bd5a4e92`, tree `0b112276285361c4574ea852ea481df8212bbc6d`, JIT publication `bb583c3fec1a39970c28447f9ea50fbb45f3fa41`, Plan blob `0d479cdfd8e990e548cc2936490feb7306b7e952`.

The original exact aggregate caller reproduced an intake that omitted an earlier required finding. Six candidate intake controls verify omission refusal, explicit resolution, missing and tampered capsule, ordered earlier resolutions with a skipped capsule-less row and optional finding, and reopening an earlier resolution. Five historical controls independently check request digest and postimage for modern and compatible legacy reads, unknown request digest, changed append, and a previously unresolved finding.

Fresh first-party exact tests and legacy readback.

### legacy

Authenticated historical native recovery intake and activation at 00ba773e939fb992c421680e06ab174049c7471b.

### focused

........................................................................ [ 52%]
..................................................................       [100%]
138 passed in 2.90s

### rerun

configfile: pyproject.toml
collecting ... collected 1 item

packages/aitm-core/tests/integration/test_c61.py::test_evidence_only_rerun[local-rerun] PASSED [100%]

======================== 1 passed in 433.60s (0:07:13) =========================

### stopped

configfile: pyproject.toml
collecting ... collected 1 item

packages/aitm-core/tests/integration/test_c61.py::test_evidence_only_rerun[shared-stopped] PASSED [100%]

======================== 1 passed in 809.68s (0:13:29) =========================

### strict

..............................................                           [100%]
4006 passed in 61.22s (0:01:01)
Combined 1 file
Wrote JSON report to /tmp/aitm-487-delivery/coverage-1121-964a2b484/coverage.json
Measured 87 required Core files


### collection

packages/aitm-core/tests/unit/test_workspace_filesystem.py::test_parent_validation_rejects_unreadable_or_moved_parent[False]
packages/aitm-core/tests/unit/test_workspace_filesystem.py::test_parent_validation_rejects_unreadable_or_moved_parent[True]
packages/aitm-core/tests/unit/test_workspace_filesystem.py::test_confirmed_loser_discard_checks_exact_preimage_without_publishing[False]
packages/aitm-core/tests/unit/test_workspace_filesystem.py::test_confirmed_loser_discard_checks_exact_preimage_without_publishing[True]

4097 tests collected in 5.42s

### ruff

All checks passed!
534 files already formatted

File-scope and external call guard passed. The independent task reviewer found no blocking defects.
