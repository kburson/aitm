**APPROVE**

All three files check out against `build.py` at head, and nothing requires changes in this PR.

- **Generation tests** (`test_index_build_generation.py`):
  - Pointer validation covers each rejection case and the trailing-newline accept case.
  - The pointer is published only after the candidate build succeeds.
  - Extended corrupt codes are masked correctly (`SQLITE_CORRUPT | 1<<8`).
  - `SQLITE_BUSY` re-raises without creating a candidate.
  - When the atomic replace fails, the temporary pointer is cleaned up and the old pointer is kept. The test uses identity assertions on the raised error.
- **Store tests** (`test_index_build_store.py`):
  - The `tree_view` double checks the exact `diff-tree` arguments, the pinned tree, and the blob request set.
  - The three diff modes cover the cases that matter: a full diff, a diff missing removed owners (the `present - groups.keys()` path), and Git failure leading to a full rebuild.
  - Rollback tests compare `iterdump()` and check `in_transaction`, which proves the `BEGIN IMMEDIATE` and `with connection` pairing really rolls back.
  - The WAL test checks the exact call order, including `close()` on failure.
- **Projection tests** (`test_index_projection.py`):
  - Owner classification has negative cases for paths that merely look similar.
  - Title fallbacks are covered: non-string title, empty title, and unclosed frontmatter.
  - Duplicate-sequence dedup is covered by the trailing replayed graduation.
  - Lessons are filtered by payload type.
- **Coverage:** Every branch in `_store`, `_changed_owners`, `active_index`, `_publish_generation`, and `index_snapshot` appears to be reached, so the 90% line and branch target looks plausible. I have not run the tests.
- **Portability:** Non-ASCII names appear only as Git path strings, never as filesystem paths. All filesystem work uses `tmp_path`.

### Optional ideas (non-blocking)

1. In `test_index_build_generation.py`, the recovery test (`test_index_recovery_builds_new_generation_before_swapping_pointer`) could assert `set(case.parent.iterdir()) == {case.previous, case.candidate, case.pointer}`. This would prove the real `_publish_generation` path leaves no `.aitm-index-*` temp file. Currently only the stubbed-replace test checks that.
2. `DiffRepository._oid = Repository._oid` in `test_index_projection.py` depends on `Repository._oid` reading only `self.oid_length`. A short comment noting that dependency would make a future break easier to diagnose.
3. In `test_index_build_store.py`, the `diff-unavailable` case could also include a removed idea or draft owner. That would exercise the path where an authored owner has no remaining paths (line 170 false, then the non-story fall-through). The case is already reached indirectly, so this is only for clarity.
