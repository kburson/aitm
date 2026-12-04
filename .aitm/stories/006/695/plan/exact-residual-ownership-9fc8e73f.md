# Exact residual ownership at 9fc8e73f

Read-only independent reviews classified the 231 legacy guard rows on
trunk `9fc8e73fdeea22e95bd91053866afd99f5c5dfd4`. Duplicate fingerprints
and two categories on one call are counted with guard multiplicity.

| Area | Git | Filesystem | Process | Total |
| --- | ---: | ---: | ---: | ---: |
| Core packages | 65 | 30 | 0 | 95 |
| Usage packages | 6 | 44 | 0 | 50 |
| Tooling, workflow and Make | 13 | 64 | 9 | 86 |
| **Total** | **84** | **138** | **9** | **231** |

## Core

All 95 rows map to concrete call sites. #888 and #890 own three
retained-blob and six ref-validation rows. The latter keeps Git
arguments and launch counts unchanged and lets native G02 exercise the
same selected validator through repository construction.

Next standalone slices are shared installation descriptor reads
(`load_installation`, `_active_installation`, two filesystem rows) and
the four exact common-directory lookups
(`cli/read._read`, `services.load_installation`,
`setup/journal.state_directory`, `store/fetch._ContinuityStore.__init__`).
The descriptor reads can use the selected state filesystem proven by
`test_durable_state_writes_preserve_exact_bytes_and_surface_fsync_failure`.
Retain C08/C11 fake ownership and malformed descriptor assertions.
The four Git callers need identical one-launch argument and newline
handling. Delivery `_fenced` has different framing and stays separate.
The uncounted raw `Workspace._source` common-ancestor query still
requires selected ownership. Core `delivery/trees.py` needs separate
object alternates, Git-profile and history analysis before permissions
can change.

## Usage

There are 48 direct bypass rows and two package resource reads in
`pricing.load_rate_card` and `load_monitor_rate_card`. Review the two
versioned resource cases at their package loader boundary. Keep their
digest and installed-wheel checks.

Prioritize the recovery fence first. Route `monitor_recovery`
`_confirm_readback` and `_records` through the selected pin's sync and
listing operations. Keep lock and check order, exact draft exclusion,
the existing real after-link fsync witness and fake before-link
interruption. Next isolate journal genesis (three rows) and journal
durability (five) separately. Existing genesis, sidecar and parent sync
witnesses cover exact reopened bytes. Other independent slices include
Registry and Scope snapshots, control inbox and owner document,
scheduler persistence, scope grants, pilot executable custody,
installer state and supervisor locks/cleanup.

The six pinned-report Git rows include the module-level
`session_publication._read` (`ed823ee8dee0`), not the native publisher's
distinct method. Split private fetch/ref cleanup from ancestry and push
custody. Preserve exact configured endpoint, native non-forced push,
and the existing replay, stale-remote and lost-ack assertions.

## Tooling and workflows

- Product shard filesystem custody has seven rows. Preserve exact
  assignment, phases, receipts and original coverage inputs. Include
  coverage enumeration and JUnit I/O, whose calls fall outside the
  current detector. Existing typed-Pytest and coverage tests are in
  `tools/ci/tests/test_category_sweep.py`.
- Category checkout and identity has four rows across two launches.
  Preserve the exact detached source, tracking cleanliness, sanitized
  environment and standalone copied object history. Keep category
  routing fake-backed and reuse exact local checkout evidence.
- Fast shadow pytest has one direct launch. Use the existing selected
  pytest runtime while preserving output, traceback and observer paths.
- `PlanningGit._run` already owns the shared subprocess wrapper in
  `tools/board_sync/blocked_by.py`. Verify that exact process row before
  promoting it. Category history provisioning and scheduled shadow
  source checks need exact runner-site disposition. The Make dashboard
  route's fetch has a real tracking-ref side effect to preserve.
- The isolated pilot's source-binding slice has six rows from two Git
  launches and two file reads. Its proof needs the exact clean source,
  digest and issuer bytes, and can stay independent of live provider
  or credential access.

Each implementation slice uses one PR, an estimate of at most four
hours, the current signed and landed checks, and named successor proof.
