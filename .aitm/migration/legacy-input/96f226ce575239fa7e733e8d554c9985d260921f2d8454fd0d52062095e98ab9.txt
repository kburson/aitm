# APPROVE

The three new test files exercise `capture.py` against the production module at head. Each test drives a specific branch and asserts an exact outcome, with scoped doubles.

- **Applicability tests:** the exported-capture checks cover every rejection condition in `capture_applicable` and `_check_export`: receipt type, link count, mode and bytes; directory aliasing; private mode; inventory; per-file mode, link count, bytes and symlinks; and walk errors. The retained-manifest checks cover each stale coordinate, tracked and extra drift, output overlap, and source drift during readback.
- **Admission tests:** these cover every `_source` refusal and assert that no export directory is allocated on refusal. They also cover tree-entry qualification, 128-path blob batching, case-sensitive extra matching, reserved `.git` paths, and both metadata observations in `_read_extra`, including descriptor closure.
- **Workflow tests:** these pin lock-held sequencing, the exact sorted manifest and modes, destination refusal before staging, and discard on each drift path.
- **Fixtures and portability:** fixtures are immutable module constants or per-test `tmp_path` trees, and teardown restores write bits. `tmp_path.resolve()` is used where `resolve(strict=True)` equality matters, which handles the macOS `/private/var` alias. `os.mkfifo`, `O_NOFOLLOW` and `hardlink_to` work on both darwin and Linux.
- **CI catalog:** the diff contains no catalog changes.

I found no correctness defects that require changes.

### Optional ideas (non-blocking)

1. **`test_capture_applicability.py` — `test_export_rejects_file_replaced_between_stat_and_read[symlink]`**
   - **Issue:** this case would pass even without the `read_workspace` hook. `_check_export` calls `lstat` on the entry before the hook runs, sees a symlink, and returns `False` from the `not S_ISREG` check alone. The `removed` case does depend on the hook, because without it the target is a valid regular file and the result would be `True`.
   - **Suggestion:** either add an assertion that the hook fired, such as a call counter, or drop the symlink parametrization to avoid implying race coverage it doesn't provide.

2. **`test_capture_source.py` — final `os.fstat(parent)` / `EBADF` assertion**
   - **Issue:** this checks closure by descriptor number. If anything opens a file between `_read_extra` returning and the assertion (for example a plugin or a parallel thread), the number can be reused and the test would flake.
   - **Suggestion:** a more robust approach is to wrap `os.close` in the patched namespace, or spy on the `_parent` context exit, and record that the parent descriptor was closed.
