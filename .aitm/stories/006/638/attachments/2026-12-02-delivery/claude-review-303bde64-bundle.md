**Verdict: CHANGES REQUESTED.** One blocking gap. The rest of the suite detects real regressions: structure, byte binding, read bound, staging order, receipt validation and normalization. Doubles sit at the filesystem and SQLite boundary, not inside the unit.

## Blocking

**1. The manifest privacy gate is executed but never asserted** (`test_backup_bundle_unit.py:391-396`, `:526`; source `backup.py:462-463`)

`manifest_stat` always returns a private regular file, and `check_manifest_acl` is a no-op. Deleting `_private(os.fstat(fd))` or `_check_acl(fd)` from `_verify_bundle` would pass every test.

This is the only check that the authenticated manifest is not group- or world-writable, a hardlink, or another user's file. 100% coverage hides that it is unasserted.

**Fix:** add a parametrized test. Make `manifest_stat` return one of:
- `st_mode=0o100644`
- `st_nlink=2`
- `st_uid=os.geteuid()+1`

Separately, make `check_manifest_acl` raise `LedgerError`. For each case, assert:
- `BackupError` with message `^Invalid private recovery backup$`
- `fs.published == []`
- `fs.manifest_limits == []`, which proves the read never happened

## Optional (consequential)

**2. Final pin rechecks are unobservable** (`:299-300`; source `backup.py:469-470`)

`Directory.check` never fails, so removing `bundle.check()` or `staged.check()` passes. The double also raises `AssertionError`, while the real `_PinnedPath.check` raises `LedgerError`. That would escape normalization if anyone tried to test it.

**Fix:** give `BundleStorage` a `replaced: set[Path]` field. Have `check` raise `LedgerError` for members. Add a case that marks `SOURCE` replaced after `_write_authority` (e.g. from inside `publish`) and asserts the normalized error.

**3. Integrity check accepts a weaker implementation** (`:166-170`)

The damaged case is a single row. A regression to `fetchone() != ("ok",)` would still pass, even though real `integrity_check` can return `ok` followed by error rows.

**Fix:** use `Rows((("ok",), ("row 5 missing from index",)))`.

Similarly for `:179-181`: `(1, 12, 3)` fails on `busy`, so a regression that checks only `row[0]` passes. Add `Rows(((0, 12, 12),))`.

**4. Brittle call-count coupling** (`:582-584`)

`(receipt_entry, effect) * 2` pins how many times `_anchor_commit_sequence` runs across `_authority_names` and `load_registration`. A harmless refactor that caches or reorders the lookup would fail. The meaningful contract is that every lookup uses cutoff `SEQUENCE`.

**Fix:** assert `{c for _, c in fs.commit_reads} == {SEQUENCE}` and `{e for e, _ in fs.commit_reads} == {receipt_entry, effect}`.

`BundleStorage.execute` (`:399`) matching SQL substrings is similarly text-coupled. It is acceptable, but the in-fake `sequence <= cutoff` filter already enforces the semantics.

**5. Weak failure-location assertions** (`:706-708`)

`message in str(context)` is a bare substring check ("proposal", "registration"). The staging-read assertion only proves something under `STAGING` was read, not that failure came from `load_registration` after `_write_authority`.

**Fix:** assert `fs.published == [STAGING / n for n in (REGISTRATION, ATTESTATION, PROPOSAL)]`. Match the exact `LedgerError` text from `service`.

**6. Unreadable-manifest test does not pin where it failed** (`:780-794`)

A regression that moved the manifest open after `_write_authority` would be caught by `published == []`. However, nothing proves authority was read before the failure.

**Fix:** also assert `MANIFEST not in fs.reads` and `fs.manifest_limits == []`.

**7. `backup.os` is replaced wholesale** (`:527-539`)

Any new `os.*` call in the verify path raises `AttributeError`, which is not normalized. That is a loud failure, not a false positive, so it is acceptable. Patching only `listdir`, `open`, `fdopen` and `fstat` via `monkeypatch.setattr(backup.os, ...)` is not equivalent because it leaks to global `os`. Keep the namespace, but add a comment naming the four entry points so the coupling is intentional.

## Fixture notes (no action needed)

- `bundle_material` is module-scoped and immutable (tuple files, frozen view).
- `bundle_storage` copies `files` per test and mutates only `fs.view`.
- Monkeypatch teardown order correctly unwinds the nested `backup.os.open` patch at `:786`.
- The shared `Ledger` instance is safe as long as `Ledger` holds no per-call caches.
- `os.geteuid` and `O_NOFOLLOW` are POSIX-only, which is consistent with the stated macOS and Linux targets.

## Regressions that would still pass today

- Dropping the manifest `_private` or `_check_acl` call (blocking).
- Dropping the trailing `bundle.check()` or `staged.check()`.
- Integrity checking only the first row.
- Checkpoint checking only the `busy` column.

**CHANGES REQUESTED**
