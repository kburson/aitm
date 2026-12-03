**APPROVE**

The PR diff is unchanged from the approved head, and nothing that landed on the base interacts with it.

**Base changes vs. PR scope**
- The three added base files are under `packages/aitm-usage/tests/`: `test_backup_bundle_unit.py`, `test_backup_publication_unit.py` and `test_backup_restore_unit.py`. The PR's three files are under `packages/aitm-core/tests/unit/`. The paths are disjoint, so neither side's change can conflict with the other.
- **Module basename collision:** none. The base adds `test_backup_*_unit`; the PR adds `test_provision_{admission,storage,workflow}`. Even under pytest's default `rootdir`/`prepend` import mode, no two modules share a basename.
- **Fixture collision:** none. The PR's fixtures (`authority`, `captured`, `tool_paths`, `discovered_tools`, `applicable`, `identity`, `environment`, `artifact`, `receipts`, `installer_receipt`, `workflow`) are all defined inside their own modules. The PR adds no `conftest.py`, and the base adds none in a shared ancestor. Module-local fixtures can't leak across packages.
- **Shared support imports:** the PR imports `tests.support.c07` and `tests.support.planning_repository`. The base change touches neither.
- **Production code:** neither side modifies it. The PR exercises `aitm_core.verification.provision`, and the base adds no edits to it.

**`tools/ci/category_sweep_catalog.tsv` (modified on base, untouched by the PR)**
This is the only shared surface. A test-only story editing it most likely registered its own `aitm-usage` backup test files. That edit cannot break the PR's files. The question that remains is the one from my earlier optional note 1: whether the catalog must list each new test file for coverage or category sweeps. That was already a non-blocking question against the old base, and the base change doesn't make it worse. If the catalog is enforced, for example by a check that fails on uncataloged test files, the GitHub check on the tested merge `92524ccf` (tree `c474ad2e`) will surface it. Look at that check's status before merging rather than treating it as a review finding.

**Regression scan of the current diff:** nothing new. The diff matches the content approved at `b5d9e325`, so the earlier assessment still holds:
- `monkeypatch` scoping
- `tmp_path.resolve()` handling
- write-bit restore on teardown
- `os.walk` substitution
- exact argv and environment assertions in `_sync`

No blocking issues for head `cf6ca260` on base `63aac45d`.
