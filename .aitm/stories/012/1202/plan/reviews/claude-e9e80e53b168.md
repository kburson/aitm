[11:11:19]
VERDICT: PASS

This is a static review of the supplied diff and documents. I ran nothing, and I did not recompute the fixture hash chains or inspect the unsupplied `session.py`, `SQLiteStorage` or Core tests. CI success is treated as the coordinator's evidence only.

## Rationale

I found no defect in the new Usage code that breaks #1202's three acceptance criteria. Cross-story ownership (#1203 reduction, #1207 send recovery) is not held against this PR.

**Enrollment before work (AC1).**
- `MetricsHost.accept` gates on `selected(plan) == roster`, so consent and generation are rechecked.
- `MetricsJournal._admit` rejects any fact without a producer binding whose half-open window `[start, stop)` contains `at_ms`.
- A root pickup must satisfy `when == binding[0]` and be sequence 1, so no scoped fact can precede enrollment.
- An absent observer returns `observer_gap` and persists no binding.

**Replay without re-dating (AC3).**
- `_append` checks bytes-equal first. An identical replay returns `duplicate`.
- A shifted `at_ms`, a forked event or a reused occurrence fails `existing == [(fact,)]` and is quarantined.
- `UNIQUE(event)`, `UNIQUE(occurrence)` and the `(revision, producer, seq)` key back this up in SQLite.
- `dispatch` commits the intent before `forward()`, and a restart returns `duplicate` without forwarding.

**Detection (AC3).**
- Clock reversal, missing pickup, missing ack, missing flush and range gaps are covered, with `checkpoint_conflict` for contradictory pins.
- Session switches are quarantined unless an authenticated predecessor revision exists at the effective boundary. This is the A→B switch case (`test_session_switch_is_prospective_only`, `test_acknowledged_switch`).
- Old bindings are closed even when the successor is refused (`test_unpinned_switch_closes_previous_binding`), so A cannot be credited with B's work.

**Python 3.13 and Pydantic 2 semantics.** None of these possible objections holds:
- **Bool as int.** `natural` uses `type(v) is int`, so `true` is rejected (the `sequence=True` test). This matches Pydantic strict `Nat`.
- **Trailing newline in IDs.** `re.fullmatch` rejects `"abc\n"`. Pydantic `pattern` uses Rust regex, where `$` does not match before a trailing newline. Usage and Core agree.
- **Canonical form.** `json.dumps(sort_keys=True, separators=(",",":"))` equals RFC 8785 here. The closed grammar admits only ASCII refs, hex digests, integers below 2^53, `null` and `false`, so the UTF-16 versus code-point key order, escaping and number-format differences cannot arise.
- **Duplicate keys and NaN.** `json.loads` last-wins or NaN cannot slip through, because the re-serialized envelope must equal the raw bytes.
- **Set against dict keys.** `required <= row.keys() <= ...` is valid, since dict views support set comparison.
- **Array to tuple.** Core `decode_record` uses `model_validate_json`. Strict mode accepts JSON arrays for tuples there, so `Scope.parents` is not mis-rejected.

I checked Usage's `_FIELDS` against the Core models in the supplied `contract.py`. Required and optional sets match, and `exclude_defaults` omission is consistent (`previous` has no default and is emitted as `null`).

**Evidence.** The 35 tests in the diff match the 35 catalog rows, which fits 102 + 35 = 137. The coverage and CI claims are internally consistent. The disclosed gaps are honest: native suite not rerun, FSEvents failures reproduced on baseline, synthetic receipts, and no production terminal authority.

## Non-blocking weaknesses

Recommend fixing or tracking these.

1. **Receipt uniqueness is keyed by `operation`.** The `_admit` query is `(revision, story, operation, kind)` in `metrics_journal.py`. A second notification or ack for the same story, route and cycle under a different `operation` returns `stored`, and `MetricsHost.dispatch` would then call `forward()` again. Tests only cover a reused operation (`test_receipt_is_unique_even_after_revision`). Within one cycle there is one completion generation, so a stricter key such as (story, route, kind, cycle) is safer. Otherwise #1207 must guarantee deterministic keys. Failure example: a retry wrapper that mints `send3` after a timeout would send a second completion message and record a second `channel_ack`.
2. **Quarantine discards evidence.** `_append` records only a revision-level `quarantined` reason, with no digest, event ID or kind. Recovery in #1207 cannot tell which observation conflicted. Persist a (revision, event, digest, reason) row.
3. **Core compatibility is asserted, not tested here.** The docstring on `test_core_roundtripped_exchange_fixture` claims byte verification by Core. No test in this PR executes Core. If the Usage grammar drifts from `contract.py`, nothing fails. Add a Core-importing check in the Core suite or an isolated Usage test.
4. **Private coupling.** `SessionSelection` calls `SessionStore._transaction`, `_selection_generation` and `_select`, and the test builds `SessionStore.__new__` with a monkeypatch. Add a public accessor. The PR also does not touch `session_watch.py` or `delivery_capture.py`, although the plan says to adapt their gates. State that the v2 adapter is parallel on purpose.
5. **Exceptions versus statuses.** `accept` raises `ValueError` instead of returning a status when the roster keys differ from `plan["producers"]` or the plan is malformed. `hold()` re-decodes the plan and can raise inside its own error path. Return `disabled` or a gap instead.
6. **Global ID uniqueness.** `event` and `occurrence` are unique across all projects. Two projects' observers using counters like `s1_1` would quarantine each other, and no test covers two projects. Document that observers must namespace IDs.
7. **Smaller points.**
   - `_prior` rejects prior facts with `at_ms >= boundary`, but the switch path only rejects `> boundary`. Align them.
   - A late plan with an earlier boundary can overlap a binding already closed by a failed later admit.
   - The `facts`, `plans` and `gaps` tables are unprefixed and unversioned (`IF NOT EXISTS`, no `user_version`).
   - Facts after a story's ack within the same cycle are accepted. That is #1201's job to reject, but note it.
   - A producer with no facts can never clear `missing_flush`, because a checkpoint needs a head digest.
   - `terminal_pin` is first-write-wins, so a later legitimate, higher checkpoint becomes a permanent `checkpoint_conflict`. This is correct only if the Authority publishes terminal checkpoints only.

The 47 ms reduction claim, the `enrollment.json` trace and the Core round trip are manual coordinator evidence that I could not reproduce from the supplied material. They do not establish production terminal authority, as the checklist itself says.
