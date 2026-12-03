**PASS.** All three blocking issues are fixed, and every optional item is addressed. Two points below need a quick confirmation, but neither blocks.

## Blocking: resolved

**B1: Binding guards masked by the `Workspace` double.** Fixed. Both `coordinates` and `require()` now come from `requested`, so the store agrees with the request.
- If the purpose guard is deleted, `require()` returns `requested`, which equals `binding`, and capture proceeds. The test fails, as it should.
- If the source or branch guard is deleted, the code reaches `binding.source.commit` or `_direct_ref(repo, None)`. Neither raises `CaptureUnavailable`, so the test fails.
- `superseded-binding` still isolates the `!= binding` comparison.

**B2: Aliased directory never reached `resolve()`.** Fixed. `alias / name` passes `lstat` because the symlinked ancestor is followed and the leaf is a real directory. The private-mode, receipt and `_check_export` checks also pass. `_outside_worktrees` passes because `tmp_path` is not a registered worktree. That leaves the `resolve()` comparison as the only rejecting check.

**B3: `open-file-changed` did not isolate before/after.** Fixed. With `len(calls) == 1`, only `before` diverges and `after == current` still holds. This assumes the perturbed fields leave `st_mode` regular, so that the `S_ISREG(before.st_mode)` check does not fire first. The earlier version had the same dependency, so nothing new is introduced.

## Optional: resolved
- **O1:** The `pytest.raises(PermissionError)` on `_check_export` now catches removal of `onerror=fail`.
- **O2:** The `failed-head-observation` case isolates `head.returncode`.
- **O3:** Batch-size bound plus union equality. An unexpected path raises `KeyError` in the fake, which is fine.
- **O4:** The first and last `source` events bracket exactly 1 tree read and 2 extra reads. This preserves the security property without fixing the order of the reads.
- **O5 through O8:** Done as suggested.

## Nonblocking: please confirm
1. **Do any `binding_changes` cases in `test_capture_source.py:243-255` change `scope`, `identity`, `generation` or `session`?** If one does, it used to be rejected by the `assert` in `require()` or by the `!= binding` mismatch. Now `require()` echoes the change back, so the case may pass for a different reason or stop rejecting. If such cases exist, give them their own drift branch, like `superseded-binding`.
2. **`(stream,) = streams` assumes `fdopen` runs in every parametrized case.** A case where `os.open` itself fails, such as a symlink leaf with `O_NOFOLLOW` raising `ELOOP`, would leave `streams` empty. The test would then error with `ValueError` instead of asserting closure. If any case can fail at `open`, assert `all(s.closed for s in streams)` instead.

**PASS**
