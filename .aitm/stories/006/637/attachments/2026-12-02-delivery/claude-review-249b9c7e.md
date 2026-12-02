# Review: #637 installer unit tests at `249b9c7e` (base `cd6603ae`)

**Verdict: changes requested.** There are two blocking findings, and both need only test changes. The five audited changes are sound. In `transaction`, though, the lifecycle doubles never fail and never check their arguments. That leaves several safety statements in `install.py` deletable with every test still green, even though line and branch coverage is 100%.

## Audited changes: confirmed

| Change | Assessment |
|---|---|
| `_observe_installer_os` (runtime:73) | It patches the correct owner, `install.os`, and leaves `ledger`'s real `os` alone. Patching `open`, `fstat` and `stat` can fail the checks, and the EBADF checks prove the descriptors are closed. |
| `HeadersOnlyZip` + `_WHEEL_LIMIT=1` (runtime:218) | If the size check moved after `archive.read`, `pytest.fail` would raise past the `except (BadZipFile, …)` and the test would fail. |
| `approved_wheel_bytes` module scope (runtime:66) | It shares only a `(bytes, str)` tuple, and `_FILES` is a `MappingProxyType`. `runtime_paths` builds a fresh `files` dict and filesystem for each test, so mutable state is not shared. |
| Post-disable ownership (agent:531) | `disable` swaps the job, and the test asserts no `bootout`. It would catch both a missing post-disable inspect and an inspect that ignores ownership. |
| Flush ordering (agent:117; runtime:663) | The registration fake publishes bytes only on `flush` or close. The runtime test reads through the real path inside `fsync`. Either way, fsync-before-flush fails. |
| Final prune containment (lifecycle:813) | Each final `_require_outside` (install.py:1312, 1313) is caught individually. |

## Blocking

### B1 (Medium): custody doubles in `transaction` and `prune_inputs` are inert
**Where:** `test_install_lifecycle_unit.py`:
- `transaction`: `directory`/`guard` are plain `Mock` checks (~86–87), and `inspect` is `return_value=None` (~143).
- `prune_inputs`: the pin `check` Mocks (~729).

No test makes these fail, and none asserts where they are called. The fixture also replaces `_stopped_writer` with `fence`, so the real operation-guard check never runs in these tests.

**Wrong production behavior that still passes:**
- Delete `guard.check()` before `agent.stop` in `_activate` (install.py:1106) or `_recover` (1009). A process that has lost its service lease then still stops the running service. The fence would only notice later.
- Delete `guard.check()` before `_clear_record` (1128, 1026), or `directory.check()` inside `_clear_record` (967). The recovery journal can then be cleared after the lease or control directory is lost.
- Delete `agent.inspect(plist)` in `prune_version` (1297). A version environment is then removed while a job that does not match the plist runs from it.
- Delete `bundle.check()` or `guard.check()` (1310–1311). A source bundle swapped after `verify_backup` then still authorizes deletion.

**Smallest fix:** two parametrized negative tests.
- **Activation:** set `case.guard.check.side_effect = [lost]*3`, or `[None, lost]` for the clear gate, where `lost = install.LedgerError("lease lost")`.
  - Before-stop case: expect a `recovery-required` error, `effects == [("publish", first)]`, and the journal retained.
  - Before-clear case: expect `LedgerError`, no `("clear",)` in effects, and the journal retained.
  - Add the same before-stop parameter to `test_recovery_reinstates_exact_loaded_registration`, expecting `effects == []` and the journal unchanged.
- **Prune:** parametrize over `guard`, `bundle` and `job`. Set `guard.check`, `pins[_SOURCE].check` or `tx.inspect` to raise, then assert `remove` and `install.os.fsync` were not called. In the `job` case, also assert `pin` was not called.

### B2 (Medium): `stop`/`inspect` spies ignore which registrations they authorize
**Where:** `transaction.stop` (~108) records `state.plist` and drops `*_owned`. It is used by:
- `test_activation_publishes_recovery_evidence_before_replacing_registration` (~447)
- `test_stop_and_uninstall_respect_owned_registration` (~597)

Only the recovery test asserts `stop`'s arguments (~291).

**Wrong production behavior that still passes:**
- `_activate` calls `agent.stop(candidate)`, or `agent.inspect(candidate)` at 1072, instead of using `previous`. With a running prior service, the real `inspect` raises "does not match", so every upgrade of a live service rolls back.
- `stop_agent` calls `agent.stop()` at 1249. Stopping a running service then always fails.

**Smallest fix:**
- In the activation test, add `case.stop.assert_called_once_with(case.agent, previous)` and `case.inspect.assert_any_call(case.agent, previous)`.
- In the stop test, when `have_plist and not dry_run`, add `case.stop.assert_called_once_with(case.agent, original)`.

## Recommended (non-blocking)

**R1 (Medium): `_stopped_writer` retry only covers a busy *guard*.** See `writer_boundary`/`test_writer_retries_…` (lifecycle ~911).
- **Gap:** the common race is guard acquired, then the local lease busy (install.py:940). Deleting `stack.close()` (942) would keep the first project guard held while the loop re-acquires it. No supplied test exercises the deadline `raise` (943–944) either.
- **Fix:**
  - Make `acquire` a context manager that appends to and removes from `held`.
  - Set `local.side_effect` to raise `WriterActive` on the first call and assert `held == ["guard"]` on both calls.
  - Add a deadline case with `monotonic.side_effect=[0, 10]`, expecting `WriterActive` and `sleep` not called.

**R2 (Low–Med): the dry-run subprocess stub accepts any argv.** See `planning_inputs` (unit ~80).
- **Gap:** a dry run that also runs `_CREATE_VENV` or any other process still passes, because the stub returns success without writing anything.
- **Fix:** record the calls and assert there is exactly one, equal to the `_interpreter` probe command. The runtime module's `_python_probe` / `_process_runner` pattern already does this.

**R3 (Low–Med): the surface "extra-entry" case only covers `site-packages`.** See runtime ~617.
- **Gap:** narrowing `_inspect_surface`'s directory walk (install.py:474–477) to `site` still passes. On Linux that would accept a leftover `lib64` alias or a `bin/python3`.
- **Fix:** parametrize the extra entry over `environment/lib64 -> lib`, `bin/python3`, and a top-level file.

## Optional cleanup
- **Fake `stop` never disables** (lifecycle ~108), although the real `stop` always ends with `require_stopped(disabled=True)`.
  - **What passes:** a regression that compares `was_disabled` against an `is_disabled` snapshot taken before `stop`. A rolled-back first install would then leave the label disabled.
  - **Fix:** have the fake set `state.disabled = True` and record it.
- **Prune relocation is keyed to the `_wheel` call** (lifecycle ~822).
  - **What passes:** if `_wheel` moved before the initial containment checks, deleting both final checks would go undetected.
  - **Fix:** assert the four `outside` calls come in order with `wheel` between the pairs, for example with an attached-mock call log.
- **The `.publishing-*` glob** (runtime ~1175) is only as strong as `scopes._publish`'s staging prefix.
  - **Fix:** assert exact `paths.directory.iterdir()` and `paths.retained.parent.iterdir()` contents instead.
- **The registration `fstat` fake always reports private** (agent ~131), so `_private(os.fstat(fd))` at install.py:758 can be deleted unnoticed.
  - **Fix:** add one case with `st_mode=0o100644` that expects `LedgerError`, the plist unchanged, and `"remove-stage"` as the last operation.
- **The `_Supervisor` deques script exact lookup counts.** A harmless extra `job()` call breaks tests loudly, but this cannot produce a false positive. Accepted.

## Host IO, fixture reuse and cost
- **Host IO:** I found no reachable path to host IO.
  - The agent module denies IO by default, and the runtime module stubs `subprocess` with tmp-only paths.
  - The lifecycle module relies on targeted patches plus nonexistent `/fixture` roots.
  - The lifecycle module has no autouse denial for `_pin_directory`, `_lease` and `subprocess`. Adding one is cheap hardening.
- **Shared fixtures:** no mutable shared state. Module-level `_LEDGER`, `_RUNTIME`, `_JOB` and `_HEALTH` are frozen.
- **Setup cost:** no material duplicate or costly setup.

## Scope and limits
- **Read-only:** this review covers only the supplied blobs. I ran no tests, including the permitted installer units.
- **Inferred behavior:** I inferred the behavior of `ledger`, `scopes._publish`, `backup` and `supervisor` from their call sites.
- **Unverified claims:** the 237-test count, the 701/701 line and 244/244 branch coverage, and the regression-control results are the candidate's own claims. I did not re-verify them, and I treated coverage as evidence of execution only.
- **Severity basis:** severities rest on unit-level false positives. Integration witnesses outside this set might catch some of them.
