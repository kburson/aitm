# Response to Claude’s #636 review of 35429ad3

- Candidate commit `728639d422787ce3e5b1ca4bcd207953ff3da26e`
- Mutation replay against 142 macOS watcher unit cases killed 73 of 76 mutations, with zero unexpected survivors, stale edits, invalid runs, or timeouts.
- The supplied harness’s `unit --only D09` replay killed D09. In the full watcher unit replay, the `mount` test case caught it.
- macOS arm64 passed 142 watcher unit cases. Linux arm64 passed 144. Each run measured only `host_watch.py` and covered 506 of 506 lines and 184 of 184 branch exits.
- Ruff lint and format checks and `git diff --check` passed. The follow-up adds 67 fast-unit catalog entries and preserves all existing entries. The product file matches the review baseline byte for byte.

Node IDs below are shown without their common `packages/aitm-usage/tests/` prefix. Rows with parametrization refer to the function node and its cases.

| Finding | Status | Tests added or changed | Mutants caught | Evidence |
|---|---|---|---|---|
| F01 | Fixed | `test_host_watch_unit.py::test_watch_root_refuses_each_invalid_coordinate`, `::test_watch_set_refuses_duplicate_key_for_distinct_roots`, `::test_watch_set_rejects_more_than_32_roots_before_reading_directories` | V01–V07 | Invalid coordinates vary independently. Duplicate keys use distinct paths and identities. Excess roots fail before any directory access. |
| F02 | Fixed | `test_host_watch_unit.py::test_watch_set_refuses_invalid_resource_limits`, `::test_watch_set_accepts_exact_resource_limits`, `::test_events_refuse_invalid_wait_before_polling`, `::test_linux_wait_honors_requested_and_fallback_deadlines[zero]` | V10–V16 | Independent invalid and exact-cap inputs exercise each limit. Invalid timeouts fail before polling. |
| F03 | Fixed | `test_host_watch_unit.py::test_pending_reconcile_suppresses_a_later_change_without_callback_pressure` | Q05 | The public drain emits a single reconcile hint with no callback pressure. |
| F04 | Fixed | `test_host_watch_unit.py::test_root_lost_before_first_drain_has_no_startup_hint` | Q09 | The first drain emits loss for the missing root and startup for the healthy root. |
| F05 | Fixed | `test_host_watch_unit.py::test_linux_dispatch_enrolls_only_directory_or_root_changes` | W01, W03 | The matrix checks the event consumers receive and whether the backend is asked to enroll. |
| F06 | Fixed | `test_host_watch_unit.py::test_linux_terminal_root_is_retired_before_pending_watch_read`, `::test_linux_rechecks_root_after_read_before_dispatching_stale_hint`, `::test_darwin_rechecks_root_after_wait_without_a_native_hint` | W04, W07, Q07 | Fake read and wait operations change root availability at the intended point. A wrapping spy detects stale dispatch that gets filtered before the public drain. |
| F07 | Fixed | `test_host_watch_unit.py::test_linux_wait_honors_requested_and_fallback_deadlines` | T04–T06 | The poll stub records the timeout at the OS boundary without sleeping. |
| F08 | Fixed | `test_host_watch_unit.py::test_darwin_hint_preserves_changed_and_rescan_meanings` | D09 | Individual rescan and recheck flags run on macOS and Linux. |
| F09 | Fixed | `test_host_watch_linux_unit.py::test_enrolls_nested_roots_at_capacity_and_closes_once`, `::test_missing_native_symbol_reconciles_all_roots`, `test_host_watch_darwin_unit.py::test_stream_watches_authorized_root_and_releases_native_custody` | Fixture negative controls | Strict Linux fakes raise on unexpected symbols. The Darwin fixture constructs the backend directly. Scratch removal of Linux `fsencode` or Darwin `CFStringCreateWithCString` failed the intended native-path tests. Shared fixtures confirm that their stub backend starts in the active mode. |
| F10 | Fixed | `test_host_watch_darwin_unit.py::test_startup_timeout_requests_shutdown_and_joins_owner`, `::test_close_preserves_callbacks_until_owner_has_joined` | Constructor-order control | The stub resolves readiness from the actual owner used as its target. Swapping event construction order in a scratch copy passed all 22 Darwin unit cases. The module documents which native tests exercise live-thread behavior. |
| F11 | Fixed | `test_host_watch_darwin_unit.py::test_stream_watches_authorized_root_and_releases_native_custody` | — | The signature assertions are labeled as an ABI pin and excluded from the behavior evidence. |
| F12 | Fixed | `host_watch_cases.py` with callers in both watcher test layers | — | Legacy, portable, and native watcher modules import shared helpers from one place. The native and legacy files collected together successfully. |

The first focused mutation replay exposed R03. `test_host_watch_unit.py::test_root_replaced_by_nondirectory_emits_replacement` now distinguishes a directory replaced by a nondirectory from a lost root. The replay also caught L01 with the exact startup deadline and C02 with the fake backend’s close and wake-handle assertions.

## Lessons applied

- Check whether removing a decision changes a test result. Full line and branch coverage was already possible with the ENOTDIR classification gap.
- Vary one guard input at a time and include the accepted edge. A second invalid input can let a deleted guard pass.
- Set up only the mechanism named by the test. The priority-queue scenario runs independently of callback pressure.
- Trigger state changes at the dependency boundary. A read or wait side effect makes the ordering in the test name observable.
- Assert public events first. Observe dependency calls for requirements such as resource custody or suppression of stale work that a later public drain can hide.
- Share immutable inputs and reset mutable observations per test. Raise on unexpected dependency calls that production could otherwise interpret as a reason to fall back.

## Verification scope

The replay uses all 76 original mutation definitions against watcher unit cases, per the requested test scope. Claude’s `all` selector includes integration and native execution. This follow-up ran watcher units on both platforms and collected the native and legacy modules to validate the helper import. Project-wide testing and live native execution remain outside this follow-up.

The supplied expected-equivalent list is unchanged. Its surviving entries are L05, L06, and Q08. The source fragments were applied in isolated scratch copies. Each reported kill was a pytest test failure. The same harness leaves the production file in the worktree untouched.
