**CHANGES REQUESTED.** The suite is strong overall, but three tests stay green when the guard they name is deleted.

## Blocking

**1. Binding guards are masked by the `Workspace` double**
- **Where:** `test_capture_source.py:155-159`, cases at `243-255`.
- **Problem:** `require()` always returns the canonical `binding`. For the `planning-purpose`, `missing-source`, `missing-branch` and `missing-attempt` cases, the coordinates still match, so the stub returns the original. Then `!= binding` rejects with the same message.
- **Regression that passes:** deleting `binding.purpose != IMPLEMENTATION`, `binding.source is None`, `binding.branch is None` or `binding.attempt is None` at `capture.py:66-70`. Without the source/branch guards, a stored binding missing those fields would crash with `AttributeError` instead of `CaptureUnavailable`. Without the purpose guard, capture would proceed for a planning binding.
- **Fix:** let the store agree with the request, so each guard is the only thing that rejects:
  ```python
  coordinates = (requested.scope, requested.identity, requested.generation, requested.session)
  ...
  def require(self, scope, identity, generation, session):
      assert (scope, identity, generation, session) == coordinates
      if drift == "superseded-binding":
          return requested.model_copy(update={"attempt": "replacement"})
      return requested
  ```

**2. The aliased-directory test does not reach the `resolve()` check**
- **Where:** `test_capture_applicability.py:301-305`.
- **Problem:** the alias is a symlink leaf, so `capture.directory.lstat()` (`capture.py:436`) already rejects it as not a directory.
- **Regression that passes:** deleting `capture.directory.resolve(strict=True) != capture.directory` (`capture.py:435`).
- **Fix:** alias through a symlinked ancestor. With this, every later check passes and only the `resolve()` comparison can reject:
  ```python
  link = tmp_path / "exports-alias"
  link.symlink_to(exported.directory.parent, target_is_directory=True)
  assert current.exported(replace(exported, directory=link / exported.directory.name)) is False
  ```

**3. `open-file-changed` does not isolate the before/after comparison**
- **Where:** `test_capture_source.py:556`.
- **Problem:** the case perturbs the second `fstat` (`after`). That makes `after != current` as well, so the after-vs-current check fails too.
- **Regression that passes:** removing the `_fingerprint(before) != _fingerprint(after)` comparison (`capture.py:202`). Modification during the read would then go undetected.
- **Fix:** perturb the first observation instead: `len(calls) == 1`. Then only before≠after differs, and `entry-replaced` still isolates the after-vs-current check.

## Consequential optional

1. **Walk-error test is not discriminating** (`test_capture_applicability.py:450-460`). Without `onerror`, `os.walk` silently skips the directory, and the inventory mismatch still returns `False`. So removing `onerror=fail` (`capture.py:351`) passes. Fix: inside the same `monkeypatch.context()`, assert `pytest.raises(PermissionError): capture._check_export(exported)`.
2. **HEAD `returncode` guard is never isolated** (`test_capture_source.py:297`). `(1, b"")` also fails the stdout comparison, so dropping `head.returncode` (`capture.py:98`) passes. Add a case `HEAD: (1, BRANCH.encode() + b"\n")`.
3. **Blob batching is coupled to exact batches** (`test_capture_source.py:79-82, 397-398`). The fake is keyed by exact tuples, so changing the batch size breaks the test with no behavior change. Fix: serve any subset from one dict, record batch sizes, and assert the union equals `paths` and every batch is `≤ 128`, if the bound is the contract.
4. **Exact event list is brittle** (`test_capture_workflow.py:217-223`). It fails on harmless reordering, such as reading extras before tracked blobs. Assert the security-relevant properties instead: the first and last events are `source`, there are exactly two `read-extra` events, and both follow the first `source`. The drift test already covers the recheck behaviorally.
5. **Hosted `raw.replace` can silently no-op** (`test_capture_source.py:163`). Nothing verifies it, because `policy_digest` is derived from the same `policy`. Add `assert 'trunk = "trunk"' in raw`, or drop the replacement; the hosted case's real assertion is the `RefObservation` check in the `resolve_policy` stub.
6. **Global `Path.lstat` patch lives through fixture teardown** (`test_capture_applicability.py:319`). It is harmless today because teardown uses `os.walk`/`chmod`. Scope it with `monkeypatch.context()`, as the scandir test does.
7. **Closed-descriptor check relies on `EBADF` by fd number** (`test_capture_source.py:599-603`). Reuse of the fd number by another opener would cause a false failure. The risk is low in-process, but consider recording closure via a wrapped `fdopen` stream (`.closed`) for the leaf.
8. **Naming:**
   - The `regular` case at `test_capture_applicability.py:421-447` deletes the file rather than replacing it, which covers `data is None`. Rename it to `removed`.
   - The `alias` fault at `test_capture_workflow.py:253-257` is a registered-worktree refusal.
   - `test_capture_applicability.py:290` lacks `is True`.

## Sound as written
- **Fixtures:** function-scoped and isolated per test. The `exported` teardown restores directory modes. The `export_boundary` teardown uses the captured real `_discard`. `reject_before_export` uses `pytest.fail`, which is a `BaseException` and so is not swallowed by `except ValueError`.
- **Sibling-prefix worktree parent** (`test_capture_source.py:97`): correctly catches a regression from `is_relative_to` to string prefix matching.
- **Read-back drift test** (`test_capture_applicability.py:248-264`): `next(observations, None) is None` proves the final `_source` re-read happened.
- **Drift/discard tests** verify cleanup on the filesystem, not just via the spy.
- **Receipt and export-file mutations** (receipt hardlink/mode/symlink/bytes, export file bytes/mode/hardlink/symlink, writable directories, inventory changes) each isolate a single check.
- **Platform:** POSIX-only (mkfifo, `dir_fd`, `O_NOFOLLOW`), consistent with the unit. Checks compare modes rather than probing access, so they are root-safe.

**CHANGES REQUESTED**
