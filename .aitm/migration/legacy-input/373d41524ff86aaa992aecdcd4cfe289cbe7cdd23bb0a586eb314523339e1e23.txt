**APPROVE**

I found no concrete correctness problems or regressions that need changes in this PR. The three new files cover `provision.py` in focused, separate areas:

- **Admission:** lock-file admission, tool discovery, identity, the lock, and the `uv sync` command.
- **Storage:** filesystem sealing, inventory, installer relocation and copy, and receipt readback.
- **Workflow:** `provision` and `validate_environment` decisions.

The assertions check observable results, not just that calls happened:

- Exact error messages are matched.
- `ProvisionTools`, `EnvironmentIdentity` and `EnvironmentResult` values are compared in full.
- Inventory digests are recomputed independently.
- File modes, bytes and symlink targets are checked after each operation.
- Staged directories are confirmed removed after failures.
- The exact `uv` argv and environment are checked, and the test sets ambient `UV_INDEX` and `VIRTUAL_ENV` to prove they are not inherited.

Fault paths are covered on both sides:

- Lock-file parsing: every refusal branch, plus the complete supported inventory.
- Stale identity checks at each window: during cache readback, before sync, and after inventory.
- Optional installer-cache failures: relocate, inventory and publish each fail without affecting the required environment receipt.
- `GitCommandError` and `CalledProcessError` mapping to `unavailable` or `stale`.

Mocks are scoped through `monkeypatch` or `monkeypatch.context()`. Shared fixtures are module-level frozen models or constants. Filesystem fixtures resolve `tmp_path`, which avoids macOS `/var` vs `/private/var` mismatches. The `environment` fixture restores write bits on teardown so cleanup still works after sealing. The `os.walk` substitution correctly avoids relying on permissions under a root test runner.

### Optional ideas (non-blocking)

1. **CI catalog registration.** The diff doesn't touch any CI catalog or test manifest. If the repo maps unit-test files to modules for per-file coverage gates, as earlier stories may have done, confirm these three files are picked up. Otherwise the ≥90% line and branch gate may not be enforced for `provision.py`.
2. **Test name.** In `test_provision_storage.py`, `test_walk_propagates_directory_read_failure` exercises `_walk` through `_installer_inventory`. A name like `test_installer_inventory_propagates_directory_read_failure` would make it easier to find if it fails.
3. **Seal-failure state.** `test_seal_refuses_a_hardlink_without_changing_its_original` could also assert what happens to the partially sealed tree. That would document whether `_seal` is expected to leave earlier entries read-only when it refuses part-way through.
