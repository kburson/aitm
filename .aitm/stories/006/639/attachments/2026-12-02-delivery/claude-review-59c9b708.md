# Review: candidate 59c9b708 — provision unit tests

**Verdict: CHANGES REQUESTED.** Three plausible regressions pass the suite even though line and branch coverage is 100%.

## What's solid

- **Storage tests use real files and an independent oracle.** `_digest`, `_environment_digest` and `_artifact_digest` are computed by hand, and their hard-coded row order is correct under Python tuple sorting (`lib` < `lib-alias` < `lib/settings`). That means sorting, modes, hashes and links are all checked against real filesystem state.
- **Lock tests use real `flock` and `O_NOFOLLOW`.** They check the 0o700/0o600 modes, contention, release after an exception, and `ELOOP` without touching the target. They are portable across macOS and Linux.
- **The `_sync` test proves ambient isolation.** It sets `UV_INDEX` and `VIRTUAL_ENV` in the environment and then asserts the child env dict exactly.
- **Test doubles are placed well.**
  - In the workflow fixture, `_lock` sets `state.guarded`, and every guarded stub asserts it. This verifies that readback, staging, sync and publish all happen inside the lock.
  - `_copy_installer` defaults to raising `AssertionError`, which the production `except (OSError, ValueError)` cannot swallow.
  - `mkdtemp` is stubbed without `parents=True`, so it also detects removal of `runtimes.mkdir`.
- **The copy-refusal cases are isolated.** The `alias` case at `test_provision_storage.py:433-441` rewrites the inventory digest so that only the `resolve` check can reject it.
- **Fixtures are function-scoped and clean up properly.** The `environment` teardown restores write permission and works through `_alias_runtime` symlinks. Module constants are immutable models.

## Blocking

**B1. `validate_environment` never checks that the caller's `prepared` matches.**
- **Where:** `test_provision_workflow.py:388-417`.
- **Regression that passes:** changing `provision.py:476` from `_cached(...) == prepared` to `_cached(...) is not None`. All four states still pass. The function's core contract ("exact published receipt") goes unverified, so a caller holding a stale runtime or receipt would be reported `ready`.
- **Fix:** add a state where `observed` returns a different `PreparedEnvironment`, for example `replace(expected, receipt=expected.receipt.model_copy(update={"inventory_digest": "0" * 64}))`, or a different directory. Assert `stale` with the generic reason.

**B2. The remote-wheel hash checks only ever use single-wheel lists.**
- **Where:** `test_provision_admission.py:233-264`.
- **Regression that passes:** changing `any(not ok …)` to `all(not ok …)` at `provision.py:156`, or checking only `wheels[0]`. Either change would admit a lock where one artifact is unhashed, which is a supply-chain integrity regression.
- **Fix:** add a case with two wheels, the first valid and the second missing its hash: `wheels = [{ url = "{WHEEL_URL}", hash = "sha256:{WHEEL_DIGEST}" }, { url = "{WHEEL_URL}" }]`. Preferably cover the `url` source kind as well as `registry`.

**B3. The offline `_copy_installer` double breaks its contract, so the `not offline_only` guard is only covered vacuously.**
- **Where:** `test_provision_workflow.py:254-255`. `return_value = True` claims the destination was populated, but nothing creates `uv-cache`.
- **Regression that passes:** deleting `not offline_only and` at `provision.py:535`. Offline runs would then relocate the copied cache and overwrite the existing installer marker so it points at the new runtime. Branch coverage can't tell the difference.
- **Fix:** for `verified`, use a side effect that creates the destination, for example `destination.mkdir(); (destination / "wheel").write_bytes(b"installer cache"); return True`. Then assert:
  - `unit._relocate_installer.assert_not_called()`
  - `unit._installer_inventory.assert_not_called()`
  - written paths are `[case.marker]`
  - `case.installer_marker.read_text() == "pinned installer marker"`

## Optional but consequential

1. **The stale-identity test doesn't fence off tool discovery.** At `test_provision_admission.py:411-419`, the name says "before examining its lock or tools", but only the lock is fenced by unlinking `uv.lock`.
   - If `_tools()` were moved ahead of `capture_applicable`, the test would still pass on any machine with `uv` installed, and it would run the real `uv --version`. It would fail only where `uv` is absent.
   - **Fix:** `monkeypatch.setattr(provision, "_tools", lambda: pytest.fail("tools examined"))`.
2. **Two members of the exception tuple are never exercised.** `GitCommandError` and `subprocess.SubprocessError` appear at `provision.py:480,573`. Narrowing the tuple would pass, yet `CalledProcessError` from `_tools`' `check=True` is a realistic path.
   - **Fix:** in the workflow fixture, have `identify` raise `GitCommandError` and `CalledProcessError(1, "uv")`. Assert `unavailable` from `provision` and `stale` from `validate`.
3. **The interpreter exemption is only partly pinned.** At `test_provision_storage.py:143-158`, the `wrong-python` case kills removal of the target check, but these mutants survive:
   - dropping `parent == "bin"`
   - dropping `name.startswith("python")`

   **Fix:** add cases `root/"python" → tools.python` and `bin/other → tools.python` (both absolute), each expecting "unqualified link".
4. **Only the group-write bit is tested.** At `test_provision_storage.py:167`, narrowing the `0o222` mask to `0o022` at `provision.py:271,274` passes, even though owner-writable is the realistic uv default.
   - **Fix:** parametrize the added bit over `0o200`, `0o020` and `0o002`.
5. **The hash anchor isn't tested.** At `test_provision_admission.py:239-242`, changing `re.fullmatch` to `re.match` passes. **Fix:** add `sha256:{WHEEL_DIGEST}00` and an uppercase-hex case.
6. **The published receipt's alias isn't checked.** At `test_provision_workflow.py:340-343`, `model_validate_json` may accept the document without `by_alias=True` (depending on the `AttemptFact` config), so dropping the alias could pass.
   - **Fix:** assert `case.publish.call_args_list[0].args[1]["schema"] == "aitm.prepared-environment/v1"`.
7. **One assertion duplicates the source layout.** `test_provision_admission.py:500` hard-codes `captured.directory / "source"`. **Fix:** use `captured.source_directory` so a layout change can't break the test for an unrelated reason.
8. **Some patches are process-global and order-dependent.**
   - `discovered_tools` (`test_provision_admission.py:338-341`) and `test_sync` (`:475`) patch the global `subprocess.run`, `sys.executable` and `shutil.which`, with an asserting stub. The identity test is safe only because `authority` is set up first.
   - **Fix:** keep the argument order, or patch narrowly.
9. **A module-level import limits collection.** `test_provision_admission.py:4` imports `fcntl` at module level, so the whole module fails to collect on non-POSIX platforms. This matters only if Windows collection is in scope; if so, import it inside the lock tests or skip on `os.name != "posix"`.

## Regressions that currently pass

- `== prepared` → `is not None` in `validate_environment`
- per-wheel hash check `any` → `all`, or checking only the first wheel
- removing the offline guard on cache relocation
- moving `_tools()` ahead of the applicability check (machine-dependent)
- narrowing the exception tuple
- loosening the interpreter-link exemption
- narrowing the write mask to `0o022`
- `fullmatch` → `match`
- possibly dropping `by_alias`

**CHANGES REQUESTED**
