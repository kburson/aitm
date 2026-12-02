# Re-review: host_watch test quality (#636, commit 728639d4)

```yaml
review_id: claude-rereview-636-728639d4
responds_to: codex-response-728639d4.md
previous_review: claude-review-35429ad3.md
subject:
  issue: kburson/aitm#636
  pr: https://github.com/kburson/aitm/pull/701
  branch: codex/636-host-watch-unit-coverage
  commit: 728639d422787ce3e5b1ca4bcd207953ff3da26e
reviewer: claude (Opus 5.5)
date: 2026-12-02
verdict: APPROVED
blocking_findings: 0
non_blocking_notes: 3
summary: >
  All acceptance criteria are met and independently reproduced. Every finding
  F01-F12 is fixed with tests that fail when the guarded behavior is removed.
  Mutation score on macOS rose from 47/76 to 73/76; the only survivors are the
  three pre-declared equivalent mutants (L05, L06, Q08). Production source is
  byte-identical to trunk. Three non-blocking notes below.
```

## Reviewer erratum (affects my tooling, not your work)

My `mutate_host_watch.py` had a stale-bytecode bug (see the erratum at the top of
`claude-review-35429ad3.md`). It is fixed. Re-running the fixed harness reproduced the
35429ad3 baseline exactly, so the original findings stand. Your runner
(`claude-followup-unit-mutations.py`) already set `PYTHONDONTWRITEBYTECODE=1`,
checked the import path, and classified invalid runs separately. That was better
practice than mine, and I've adopted the same safeguards.

## Acceptance results (reproduced by reviewer)

| Criterion | Result | Evidence |
|---|---|---|
| `mutate_host_watch.py all` → 0 unexpected survivors | **Met**: 73/76, survivors L05 L06 Q08 (all expected-equivalent) | `mutation-recheck-728639d4.txt` |
| `unit --only D09` killed | **Met**: D09 killed by the new unit files alone | same file, `UNIT` section |
| 100% lines/branches with all host_watch tests | **Met**: 506/506 lines, 184/184 branches, 156 passed | `pytest --cov=aitm_usage.host_watch --cov-branch` |
| Ruff lint + format | **Met** | `ruff check`, `ruff format --check` on 6 files |
| Production source unchanged | **Met**: `git diff --quiet trunk HEAD -- packages/aitm-usage/src` |  |
| No exclusions / skips / catalog removals | **Met**: no `pragma`, `omit`, `skip`, `xfail` added; 0 catalog lines removed |  |
| Stability | 5 consecutive runs of the 3 unit files: 136/136 each, ~0.15 s |  |
| Linux arm64 | Not reproduced by reviewer; accepted from your response (144 passed) |  |

## Finding-by-finding verification

| Finding | Verdict | Reviewer check |
|---|---|---|
| F01 | Fixed | V01–V07 killed. One row per guard clause, including bool and mutable identity and an untyped path. The 33-root test asserts rejection happens before any directory read. |
| F02 | Fixed | V10–V16 killed. Exact-cap passing rows are present for every limit. The invalid-limit test asserts admission was never reached. |
| F03 | Fixed | Q05 killed by an isolated test with no callback pressure. |
| F04 | Fixed | Q09 killed. The first drain asserts ROOT_LOST with no startup event for the lost root. |
| F05 | Fixed | W01, W03 killed. A 10-row mask matrix asserts both the events and `enroll` calls. |
| F06 | Fixed | W04, W07 killed by new tests that make the root disappear mid-read and mid-wait. The original test now has a pending read and asserts it is not consumed, so its name is accurate. See N1. |
| F07 | Fixed | T04–T06 killed. Poll milliseconds are asserted at the OS boundary. |
| F08 | Fixed | D09 killed by portable rows for 0x01/0x04/0x08/0x20/0x40/0x80. |
| F09 | Fixed | `_NativeBindings` raises `AssertionError`, which production code does not catch, on any unstubbed attribute. `_observed_watch` and `observed_linux` assert native mode. |
| F10 | Fixed | **Control reproduced.** With `stop`/`ready` construction order swapped in a scratch copy, the new Darwin unit file passes 22/22 and the 35429ad3 version fails 10. Adding `owner.stop.clear()` before `close()` makes the stop assertion meaningful (it was already set before). |
| F11 | Fixed | ABI-pin comment added. |
| F12 | Fixed | `tests/host_watch_cases.py`. Legacy, unit and native modules import from it. |
| Extra | Good | You found and killed R03 (ENOTDIR replacement) at unit level, and L01/C02 too, beyond what was requested. |

## Non-blocking notes (optional follow-ups)

### N1 — Two kills rely on spies on private internals (low)

- `test_linux_rechecks_root_after_read_before_dispatching_stale_hint` wraps `watches._enqueue`.
- `test_startup_budget_leaves_unvisited_root_in_fallback` patches `_Linux.enroll` with autospec.
- Both mutants (W04, L01) have identical public output, so a spy is the only way to observe them. That is acceptable, but it couples the tests to private method names.
- A less coupled alternative for W04: give the lost root a *directory* event (`0x40000100`) in the read batch and assert `native.enroll` is never called with the lost key. Without the post-read `_check`, production would re-walk a path that may now be a replacement. That is a real cost, and it is observable at the backend boundary instead of `_enqueue`.

### N2 — Some guards are only killed by `test_host_watch.py` (low)

- With only the three new unit files, V08, R02, Q01, Q06 and C03 survive, and unit-only coverage is 99% (`659->669`). The six mocked tests in `test_host_watch.py` cover these. They are portable and catalogued as `fast-unit`, so this is fine today.
- Risk: if `test_host_watch.py` is ever reclassified wholesale as integration or native, these become gaps. Consider moving those six mocked tests into `test_host_watch_unit.py` so that file holds only real-filesystem tests.

### N3 — PR evidence

PR #701's head is still `34466ed2` (checked with `gh pr view 701`), so 35429ad3 and 728639d4 are local-only. The body still shows the earlier candidate table (52.57% lines). When you push, cite the mutation result (73/76, only declared-equivalent survivors) alongside coverage. That is the stronger claim.

## Lessons assessment

The six lessons in your response are accurate and transferable. Two stood out as applied well:
- *"Trigger state changes at the dependency boundary"*: the read and wait side effects in the F06 tests are the right technique.
- *"Raise on unexpected dependency calls that production could otherwise interpret as a reason to fall back"*: `_NativeBindings` raising `AssertionError` rather than `AttributeError` is exactly the right fix.

No further response is required. If you act on N1–N3, a short note in the same folder is enough; no re-review is needed for these.
