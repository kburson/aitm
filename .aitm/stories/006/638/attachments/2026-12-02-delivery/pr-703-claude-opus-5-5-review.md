**APPROVE**

I found no concrete correctness problems or regressions that need changes in this PR. The three new files are separated by concern: bundle and candidate verification, publication and file custody, and restore and queue decisions.

- **Success and refusal paths:** Each file tests both against the production branches at head. This covers the checks in `_candidate`, `_verify_bundle`, `backup`, `_validate_queue` and `_restore_stopped`.
- **Assertion strength:** Tests check more than error messages. They verify event order, which bytes were read or published, that competing bytes are preserved, that descriptors are closed (EBADF), that guards are released, and that the swap never runs on refusal.
- **Fixture isolation:** The immutable fixtures are frozen or module-scoped. Each test gets its own copies of mutable state through per-test `BundleStorage` and `SimpleNamespace` objects. Monkeypatches are scoped by fixture.
- **Manifest proof:** The expected proof is built independently of `Ledger.pseudonymize`, so the manifest assertions are not circular.
- **CI catalog:** The new rows are complete and sorted, and their IDs match how pytest generates them.

### Optional ideas (not required)

1. **Clearer parameter IDs.** In `tests/test_backup_bundle_unit.py`, the Path-valued parametrizations of `test_conflicting_staged_authority_preserves_competing_contents` and `test_verification_rejects_changed_bytes_before_staging_authority` get the IDs `existing0`/`existing1` and `altered0`–`altered3`. These are opaque in CI output and in the catalog. Passing `ids=lambda p: p.name` or explicit strings would make them readable; the catalog rows would need updating too. The same applies to the long message-based IDs in `test_verification_rejects_structure_before_reading_authority`, where `ids=` could use just the defect name.
2. **Realistic `_IDENTITY` key_id.** In `tests/test_backup_restore_unit.py:41`, `_IDENTITY` uses a bare hex `key_id` without the `sha256:` prefix used elsewhere. It is harmless because `Ledger` is fully doubled, but matching the real format would avoid confusion.
3. **Direct sidecar coverage.** In `test_backup_publication_unit.py`, the publication fixture's `candidate` double writes the `-wal`/`-shm`/lock files that `backup()` later unlinks. A missing unlink would fail the `rglob` equality check, so this is covered. A direct assertion that the sidecars are absent before `publish_noreplace` would make the intent explicit.
