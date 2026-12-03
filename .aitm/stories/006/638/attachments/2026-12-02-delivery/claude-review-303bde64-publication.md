# Review: `test_backup_publication_unit.py` @ 303bde64

Most of the suite is solid. The manifest oracle is computed independently with HMAC rather than by calling `pseudonymize`. The tests prove that descriptors close, and the success test enumerates every file, so a leaked `-wal`, `-shm` or `writer.lock` would fail it. The fsync-after-exchange ordering is checked by the stub's own precondition. Two gaps remain: one leaves a safety guard untested, and one weakens a mutation check.

## Blocking

**B1. The containment guard on backup publication has no test (`backup.py:310`, `backup.py:390`).**
- No test places `destination` inside the live store, including through an alias or a later swap.
- Deleting both `_require_outside(live_store, destination, missing=True)` calls passes this whole file.
- The 100% branch coverage you reported likely reaches `backup.py:127` only through the restore paths (`backup.py:634`, `backup.py:671`). Coverage of that branch therefore does not protect these two call sites.
- Fix: add cases next to `test_publication_parent_closes_wrong_descriptor_and_preserves_destination` (line 185):
  - **`inside-store`:** `destination = store / "export"`. Expect `match="overlaps a replaceable directory"` and `not opened`.
  - **`recheck`:** in the `publication` fixture, add a case where `publish_file` (on `manifest.json`) swaps `live_store` so that `destination.parent` resolves inside it. Expect `"overlaps"` and `move_attempts == []`.
- The `private_root` ancestry stub returns real `(st_dev, st_ino)` values for the pin and for the validated path, so both cases are feasible as written.

## Consequential optional improvements

**O1. `replaced-inode` does not isolate the `samestat` check (lines 131–133).**
- The replacement file has the same size, but its mtime and ctime almost always differ from the original. If `os.path.samestat` is removed from `backup.py:144`, the timestamp tuple still raises.
- That mutation is therefore not reliably killed. On coarse-timestamp filesystems the case can also flake the other way.
- Fix: return `SimpleNamespace(st_dev=new.st_dev, st_ino=new.st_ino, st_size=info0.st_size, st_mtime_ns=info0.st_mtime_ns, st_ctime_ns=info0.st_ctime_ns)`, where `info0` is captured from the original before the rename. This mirrors how `changed-metadata` isolates the tuple check.

**O2. The post-manifest refusal cases match only the generic message (lines 450–452).**
- `staging-changed`, `snapshot-changed` and `store-changed` match `"Invalid private backup source or destination"`, which any `LedgerError` or `OSError` produces.
- Add `assert publication.observed_manifest == _fixture_manifest()[1]` for these cases (and for `parent-changed` and the publish cases) so the refusal is proven to happen after staging completed.
- Also, `staged.check()` likely revalidates the `work` ancestor. If so, deleting only `staging.check()` (`backup.py:387`) would still pass. Consider spying on the three `check()` calls, or changing only an entry that exactly one pin covers. That second option is not possible for `staging` unless `work` gets a sibling pin.

**O3. The fsync order assertion is stricter than the contract (line 528).**
- `syncs == [staged.fd, live.fd]` pins an order the contract doesn't require. Use `sorted(syncs) == sorted([staged.fd, live.fd])` together with `len(syncs) == 2`. The fsync stub's precondition already enforces the real ordering, that fsync happens after the exchange.

**O4. The success test never exercises anchor authority.**
- `as_of` always returns an empty view, so `_authority_names` yields only `registration.json` and the `_write_authority` anchors branch (`backup.py:266–273`) never runs in publication.
- A regression that drops anchor files or their digests from the backup manifest would pass here.
- Fix: add a success case whose view contains one accepted `SourceAnchorCommand` receipt, stubbing `_anchor_revision` and `_anchor_commit_sequence`. Assert `anchors/<id>.json` and `anchors/<id>.<seq>.attested` appear in the output files and in the manifest.

**O5. Minor:** the `symlink` case in `test_create_file_never_replaces_existing_private_bytes` is caught by `O_EXCL` alone, so dropping `O_NOFOLLOW` goes undetected. That is acceptable because `O_EXCL` is sufficient, but the test name overstates what it proves.

## Doubles, fixtures, portability

- **Placement of doubles:** the stubs of `_candidate`, `as_of`, `reader` and `sqlite3` bypass validation that belongs to other units, which is appropriate for a publication test.
- **`_observe_os`:** it replaces only `recovery.os`, so the `storage` module keeps the real `os`. That is correct.
- **Fixture scope:** function scope, built on `tmp_path`. There is no shared mutable state, and `TemporaryDirectory` cleanup is asserted.
- **Portability:**
  - `chmod` and permission checks still hold when running as root, because `_private` checks mode bits.
  - Hardcoded `"state/usage.sqlite3"` and `"writer.lock"` in the fixture duplicate the constants. Prefer `recovery._DATABASE` and `recovery.LOCK_NAME` to avoid silent drift.

## Regressions that would pass today

- Removing `_require_outside` at `backup.py:310` and `backup.py:390` (B1).
- Removing `samestat` at `backup.py:144`, under typical timestamp behavior (O1).
- Removing `staging.check()` at `backup.py:387`, if `staged.check()` covers ancestors (O2).
- Dropping anchor files from backup publication (O4).

**CHANGES REQUESTED**
