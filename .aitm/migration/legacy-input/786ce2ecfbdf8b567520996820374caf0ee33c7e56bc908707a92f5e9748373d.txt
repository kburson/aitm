The `active_index` allow-list has two untested bypasses, so the verdict is **CHANGES REQUESTED**. The rest of the suite is well built: doubles sit at the Git, filesystem and SQLite-open boundaries, rollback is checked against a full `iterdump()`, the `& 0xFF` extended-code mask is exercised, and every fixture is function-scoped with `tmp_path` / `monkeypatch` teardown. My tool calls returned no output, so this review is based only on the source you pasted. I could not check how `_entries`, `fold`, `_parse` or `Repository._oid` work.

## Blocking

**B1. `active_index` accepts names the test claims to reject** (`test_index_build_generation.py:49-67`)

Every rejected case already fails two checks at once, so neither check is tested on its own:

- **`fullmatch` → `match`/`search` passes.** The `bad-length` case has 31 characters, which fails either way. A pointer such as `planning.db.generation-<32 hex>/../../x`, or one with 33 hex characters, would then resolve outside the owned generation set.
- **Dropping `name.startswith(prefix)` passes.** `removeprefix` does nothing to `../planning…`, and the `fullmatch` still fails. A bare `"c"*32` pointer would resolve to the sibling file `cccc…`.

Fix: add these rejected cases:
```python
(b"planning.db.generation-" + b"c" * 33, False),
(b"planning.db.generation-" + b"c" * 32 + b"/../escape", False),
(b"c" * 32, False),
```

## Optional (consequential)

1. **`test_index_build_store.py:42-46` couples the test to `_entries` internals.** The fake hard-codes `_entries`' private `ls-tree` argv and output format. Any flag change in `store.validation` breaks these tests even if `build.py` is unchanged. Fix: monkeypatch `build._entries` with a stub that asserts it received `(repository, snapshot)` and returns entries with `.oid`. Or keep the real `_entries` deliberately and move the argv into one shared fixture used by that module's own tests.

2. **`test_index_build_store.py:67-69` is a brittle interaction check.** `read_blobs` requires `paths == tuple(blobs)`, which makes dict insertion order part of the contract. Reordering the request (for example, sorting by path instead of owner) changes nothing observable but fails the tests. Fix: `assert tree == snapshot.tree and sorted(paths) == sorted(blobs) and len(set(paths)) == len(paths)`. This keeps the useful "no extra reads" guarantee.

3. **`test_index_build_store.py:308` uses a diff fake that contradicts the trees.** OLD → NEW deletes `STORY_EVENTS` and `ATTACHMENT`, but the fake diff lists only `IDEA` and `GUIDE`. Both parameter cases therefore remove `story/16` only through the vanished-owner fallback (`build.py:161-166`). The realistic case, where the diff itself reports the deletions, never runs at store level. Fix: include the deleted paths in the `diff` case, and add a third case named `stale-diff` that keeps today's incomplete diff to pin the fallback.

4. **`test_index_build_generation.py:213-234` asserts cleanup that production does not do.** `set(iterdir()) == {previous, pointer}` holds only because the fake never creates the candidate. A real failed `_build_file` leaves `planning.db.generation-…`, and possibly WAL sidecars, behind, and `index_snapshot` does not clean them up. Fix: have the fake `view.database.write_bytes(b"partial")` before raising. Then assert the pointer and previous are unchanged and the set is `{previous, pointer, candidate}`. That documents the orphan instead of implying it is cleaned up.

5. **`test_index_build_store.py:210` hard-codes the index version.** It asserts `== (1,)`. Use `(schema.INDEX_VERSION,)` so a deliberate version bump doesn't look like a regression.

6. **`test_index_projection.py:306` assumes tuple-valued facts.** `facts[...] += ...` works on tuples, but if `EvidenceState.facts` values are lists it mutates the real fold output in place. Use `facts[k] = (*facts[k], *facts["core.usage.recorded"])`. Stubbing `fold` here is acceptable, since the defensive `isinstance` branch can't be reached through real reducers.

7. **Event ordering (`build.py:82-84`) is not exercised.** Every stream is already in sequence order, and duplicates are byte-identical. Dropping `sorted(...)`, or switching the dedup from last-wins to first-wins, both pass. If `fold` rejects out-of-order or conflicting duplicates, that code can't be reached and this is fine. Otherwise, add an out-of-order case.

## Regressions that would currently pass

- `fullmatch` → `match`, or a dropped prefix check, in `active_index` (B1).
- Reordering the `read_blobs` request fails tests even though behavior is unchanged (a false failure, item 2).
- Diff-reported deletions broken only at store level; this is covered at unit level by `test_changed_owners_use_only_the_pinned_name_diff_including_removed_paths` (item 3).
- Removing the event sort or changing dedup precedence (item 7).

Portability: nothing flaky. `uuid4` is pinned, there are no clocks or sleeps, and paths are `tmp_path`-relative. The only dependency is FTS5 in the bundled SQLite, which production already requires.

**CHANGES REQUESTED** (B1)
