# Re-review: 087384f3 against 303bde64

**Verdict: PASS.** All six blocking defects from the three reviews are fixed. Each fix would now catch the regression it was written for. I checked the diff and the source by reading only; I did not run the suite.

## Blocking defects

| Review | Defect | Status | Why the fix works |
|---|---|---|---|
| Bundle B1 | The manifest privacy gate was never asserted | Fixed | `test_verification_refuses_nonprivate_manifest_before_reading` changes mode, `nlink`, uid and ACL one at a time. If `_private(os.fstat(fd))` is removed (`backup.py:462`), the bad-mode, hardlink and owner cases read the manifest and publish, so the test fails. If `_check_acl(fd)` is removed (`:463`), the ACL case fails the same way. `manifest_limits == []` proves the gate runs before the read. |
| Publication B1 | `_require_outside` had no test at either call site | Fixed | **Early check (`:310`):** the inside-store test's `open_parent` calls `pytest.fail`, which raises `Failed`. That exception is not `BackupError`, so removing the check fails the test. **Late check (`:390`):** `overlap-at-recheck` redirects `destination` into `live_store` only after the manifest exists. If the check is removed, the final `_validated_path` hits a missing path and raises the generic error. The case expects `"overlaps"`, so it fails. |
| Restore B1 | `acknowledgment in pending_history` never decided a case | Fixed | In `pending-never-recorded`, every other condition holds: the receipt exists, the command matches the queue, and the digest matches. Only the history membership check rejects it. |
| Restore B2 | A retained PENDING receipt was never exercised | Fixed | In `advanced-pending`, weakening `:551-553` to `is not None: continue` would skip the replay-view check, so the test would fail. |
| Restore B3 | The `_authority` fake ignored its arguments | Fixed | `read_authority` asserts `pin is pins[_ROOT]` and the exact names. If it fails, the `AssertionError` escapes normalization, so passing `bundle` or `staged` instead fails the test. |

## Optional items, also confirmed

- **Bundle:**
  - The pin rechecks raise `LedgerError` only after publication, and the source and staging cases are separate. The test asserts that all three authority files were published, which proves failure comes from the final `bundle.check()` or `staged.check()`, not from earlier.
  - The integrity and checkpoint cases now use multiple rows.
  - Commit reads are compared as a set.
  - Error messages are matched exactly.
  - The unreadable-manifest test pins where the failure happened.
  - A comment now explains the `os` double.
- **Publication:**
  - The inode case holds size and timestamps constant.
  - The `staging-changed` case raises only for the `.usage-backup-` pin, so it isolates `staging.check()`.
  - Late refusals now assert the observed manifest.
  - Anchor publication runs the real copy and digest code.
  - The fsync order assertion is relaxed.
  - Constants are reused instead of hardcoded.
- **Restore:**
  - Arguments are asserted for `_verify_bundle`, `_require_outside` (including the two-call check before the swap) and `_session_filename`.
  - `authority-initial` is added.
  - The `WriterActive` identity is preserved through the error path.
  - Guards are confirmed released with `held` empty after both success and refusal.
  - Public delegation and normalization are tested.
  - The vacuous `observe_anchor` assertion is removed.

## Non-blocking notes

- `overlap-at-recheck` fakes the late overlap by rewriting `_validated_path` results instead of actually moving a directory. That still covers the guard at `:390`, but the test does not prove that a real ancestry swap is detected.
- The `else: observed_manifest == _fixture_manifest()[1]` branch in the refusal test now applies to every non-early case, including `native-error` and `competing-publication`. That is correct only if all of those cases really fail after the manifest is staged. Running the suite once confirms it.

**PASS**
