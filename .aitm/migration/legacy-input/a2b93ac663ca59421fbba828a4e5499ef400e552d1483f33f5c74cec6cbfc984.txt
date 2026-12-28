## Re-review: #641

**B1: fixed.** Each new case now fails exactly one guard, so each mutation is caught:

| Case | `startswith(prefix)` | `fullmatch` | Mutation it catches |
|---|---|---|---|
| `extra-hex-digit` (33 hex) | passes | fails | `fullmatch` → `match` |
| `suffix-after-valid-name` (`…/../escape`) | passes | fails | `fullmatch` → `match` or `search` |
| `missing-generation-prefix` (`"c"*32`) | fails | passes after the no-op `removeprefix` | dropped prefix check |

## Optional items

- **O1: resolved.** `build._entries` is patched on the module attribute. That works because `build.py` binds `_entries` by name with `from … import _entries`. The `ls-tree` argv is no longer duplicated. In the same-tree test, the repository is never registered, so any call to `_entries` raises `KeyError`. That keeps the reuse guarantee without the removed `_git` stub (N3).
- **O2: resolved.** `sorted(paths) == sorted(blobs)` drops the ordering dependency. It still rejects duplicate or extra reads, because the keys of `blobs` are unique and the multisets must match.
- **O3: resolved.** In the `diff` case, deletions are reported by the diff itself. `stale-diff` pins the fallback at `build.py:161-166`. `diff-unavailable` correctly adds the `DRAFT` blob, since every owner is rebuilt in that case.
- **O4/N1: resolved.** The fake now writes a partial candidate. The assertion `iterdir() - {candidate} == {previous, pointer}` passes whether or not the candidate is cleaned up, and it rejects any other leaked file, such as `-wal`/`-shm` sidecars or a `.aitm-index-*` temp file. The pointer and previous generation are verified unchanged.
- **O5: resolved.** The test now uses `schema.INDEX_VERSION`. N2 adds older and newer schema versions, and both take the `!= INDEX_VERSION` drop path.
- **O6: resolved.** Splatting into a new tuple no longer mutates the fold output.
- **O7: accepted.** If `_validated_records` rejects unordered sequences and conflicting duplicates before projection, then the sort and last-wins dedup only ever see valid input, and the existing exact-duplicate test covers what can be reached.

## Fresh concerns

None. I found no regression that the revised tests would let through.

**PASS**
