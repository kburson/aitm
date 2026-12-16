[10:35:58]
VERDICT: FAIL

I reviewed the diff and supplied documents by reading only. I ran nothing, and I treat the CI links as claims, not proof of correctness.

## Material blocker

**A prospective revision within the same story and cycle cannot continue without a fabricated pickup.** `metrics_journal.py:_admit` and `bind` require, for each revision B:

- The root pickup must exist in that revision. A non-pickup fact is quarantined unless `facts` has a `pickup` row for that `revision` and `story`.
- A root pickup must satisfy `when == binding[0]`, which is the revision boundary.
- Chains restart per revision (`sequence == 1`, `previous is None`).
- `event` and `occurrence` are unique, so A's real pickup cannot be re-presented in B.

Failure example:
1. Plan A (root 1, cycle c) is bound with a real pickup at 10.
2. Plan B has predecessor A, effective_ms 30, and adds child 2. `bind` accepts it, since `start < boundary == effective_ms` and the predecessor matches.
3. Every B fact for story 1 or child 2 is quarantined unless the observer emits a new `pickup` at exactly 30. That is a second, synthetic root pickup mid-cycle.
4. This contradicts design §A ("Add a child ... only by an acknowledged prospective revision", "Preserve the old membership and predecessor digest") and §B ("Never infer pickup"). A reducer taking first pickup per cycle across revisions will either mis-date or see duplicate pickups.

No test exercises a same-story revision. `test_acknowledged_switch` and the switch tests all change to story 2.

Fix:
- For a revision with a verified predecessor, satisfy the pickup precondition from the predecessor chain, for example by checking `pickup` in the revision lineage.
- Forbid `pickup` facts that restate an already-picked-up story in the same cycle.
- Add tests for adding a child mid-cycle and for continuing the root chain.

## Other defects to fix before #1203/#1207 consume this

1. **Duplicate acknowledgments can re-date completion.**
   - `notification` is unique per `operation`, but `ack` is not unique per intent.
   - A second `channel_ack` with a new event, occurrence, sequence and later `at_ms`, citing the same intent, is `stored`.
   - Design §E requires recovering the original receipt time. Quarantine a second ack for an intent, or require a deterministic ack occurrence derived from the intent.
2. **Clock reversal inside a chain is not tested.**
   - In `test_forks_shifts_and_private_payloads`, `fact("issue_close", fact(), at_ms=9)` fails `validate` because 9 is below `effective_ms` 10. It never reaches `_admit`'s `when >= last[1]`.
   - Add a case such as seq 2 at 11, then seq 3 at 10.
   - The reversal in a chain is also reported only as generic `quarantined`, not `clock_reversal`.
3. **Event and occurrence uniqueness is global.** `facts.event UNIQUE` and `occurrence UNIQUE` span all projects, plans and producers. With per-revision chains restarting at 1, a producer naming events by sequence (as the tests do, `s{story}_{seq}`) collides across revisions or projects. A legitimate new fact is then quarantined and tagged as a conflict. Scope the keys to project, revision and producer, or document that globally unique IDs are required, and test it.

## Test and evidence adequacy

- `assert host().gaps(b).count("switch_gap") == 1` is vacuous, because `gaps` returns a sorted tuple built from a set.
- The first quarantine in `test_forks_shifts_and_private_payloads` (`append(fact("issue_close", fact()))`) fails on authorization. It does not show the fork logic.
- Tests hand-build wire bytes with `json.dumps(sort_keys=True)`. Nothing round-trips `encode_record` or `decode_record` from Core, or shared golden fixtures, through this closed-subset decoder. Plan #1200 promised golden bytes, and Core is on the test `PYTHONPATH`. Drift between the two grammars is untested.
- `matches` and `_fields` do not re-check tree invariants (cycles, multiple parents, detached stories) that `Scope.rooted` enforces. Reliance on authority pinning is stated in the docstring but not proven.
- The story requires a sanitized enrollment trace. None appears in this diff, although it may be in planning docs I was not shown.

## Python 3.13 and Pydantic 2 checks

I found no bug that follows from these semantics.
- `type(value) is int` matches strict-mode rejection of bool.
- `re.fullmatch` with explicit ASCII classes matches Pydantic's end-anchored `^...$` patterns, with no trailing-newline gap.
- Sorted compact JSON with `ensure_ascii` equals RFC 8785 for the ASCII-only, below-2^53 domain.
- `exclude_defaults` in Core is consistent with the wire requirement that `exclusive` and `causes` be present only when non-default.
- Chained `start < boundary == p["effective_ms"]` and `allowed &= (...)` behave as intended.

## Optional improvements

- `gaps()` returns only `("disabled",)` once the selection changes, so a truncated A trace cannot report its own switch. It also does not report per-child missing pickup or handoff ack, because kinds are computed only for the root scope.
- `SessionSelection` requires `row[0] == scope["story"]`, so sessions selected on child stories cannot enroll under a root plan. It also calls private `SessionStore._transaction` and `_selection_generation`. Test the `epic != root` rejection.
- `bind` commits the caller-supplied boundary before the observer confirms pickup. A mismatched boundary leaves the binding permanently, and retries return `switch_gap` with no gap row.
- `dispatch` gives at-most-once forwarding. A crash between commit and `forward()` leaves only `missing_ack`. This is acceptable if #1207 owns `Sender.lookup`, but document it.
- `append` writes a gap row for an arbitrary unknown plan digest, which allows unbounded junk rows. A quarantined fact's bytes are not retained.
- `gaps()` calls `journal.read`, which can raise `ValueError` on revoked authority, outside the `try`.
