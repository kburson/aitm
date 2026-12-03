# APPROVE

The updated head adds no new interaction, fixture collision or regression against current base `4b716382`.

**PR scope is unchanged.** The PR diff is byte-identical to the reviewed change. It still adds only three new files, all under `packages/aitm-core/tests/unit/`:
- `test_capture_applicability.py`
- `test_capture_source.py`
- `test_capture_workflow.py`

It modifies no production code, no shared support modules and no CI files.

**No file or module-name collisions with the new base paths.**
- The base added `test_provision_admission.py`, `test_provision_storage.py` and `test_provision_workflow.py` in the same `tests/unit/` directory. Their basenames are distinct from the `test_capture_*` files, so pytest module import names don't clash. This holds whether the suite uses rootdir-relative or basename import mode.
- The `aitm-usage/tests/test_backup_*_unit.py` files are in a different package and tree.

**No shared-fixture interaction.**
- Each PR fixture (`current`, `exported`, `admission`, `reject_before_export`, `export_boundary`) is defined locally in its own test module. None is defined in a `conftest.py`, so it cannot shadow or be shadowed by fixtures in the newly landed provision or backup tests.
- All patches go through `monkeypatch`, which is undone per test. They target `aitm_core.verification.capture` attributes plus scoped `Path.lstat` and `os.scandir` overrides inside `monkeypatch.context()`. None of the base-added files exercise `capture`, so there is no cross-module patch leakage even under the same worker.
- Filesystem state lives under per-test `tmp_path`. The workflow fixture redirects `gettempdir` to `tmp_path/exports`, so nothing lands in the shared system temp directory where provision or backup tests could observe it.

**Shared imports are unchanged by the base.** `tests.support.c07` (`DEFAULT`, `PLANNING`, `WORKFLOW`, `WORKFLOW_BYTES`, `settings_at`, `installation`) is not among the changed base paths, so the admission fixture's assumptions still hold. Those assumptions include the `'trunk = "trunk"'` substring and `validated_code_ref`.

**CI catalog:** `tools/ci/category_sweep_catalog.tsv` changed on the base, and the PR adds no catalog rows. This was already true of the approved head, because the catalog existed then too, and the base edits came from already-reviewed PRs that registered their own files. I cannot see the catalog contents, so I can't confirm whether the sweep requires per-file registration for new `tests/unit` files. If it does, the GitHub check on merge `a8b5a709` is the place to confirm that, but nothing in this diff interacts with the base's edits to that file.

The two optional, non-blocking notes from the prior review still apply unchanged:
- The `symlink` parametrization of the stat/read race test doesn't depend on the hook.
- The `EBADF` assertion relies on descriptor-number reuse not happening.
