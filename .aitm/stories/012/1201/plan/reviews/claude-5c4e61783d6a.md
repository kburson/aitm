[10:52:25]
VERDICT: FAIL

I did a source review only. I ran nothing, and the CI section lists job links without outcomes, so I treat it as unverified.

## Blocking

**1. The plan-bound path rejects ordinary host evidence, and the fixtures hide it.**
`_validate` (`reduce.py`, the `assignment_mismatch` check) runs for every Fact and Contribution whenever `plans` is supplied. It requires `(assignment, actor, story, attempt)` to equal an enrolled `Assignment`. `Fact.actor` and `Fact.assignment` are optional in `contract.py`, and design A says "actor and assignment where relevant".

Concrete failures when `plans=[plan]`:
- A host `pickup`, `notification` or `channel_ack` with `actor=None` returns `assignment_mismatch`, so every measure becomes unknown.
- An owner `approval_grant` or `owner_block` fails the same way.
- A child's pickup fails if that child has no enrolled assignment.

The tests work around this instead of exercising it. In `test_issued_plan_binds_roster_clock_and_tree`, `test_prospective_membership` and `test_exclusive_conflict_only_invalidates_attribution`, every host boundary fact is stamped `actor="w", assignment="w"`. That misattributes host observations to a worker. It also makes the `missing_actor` path unreachable under plans.

This fails closed, so it never yields a wrong verified number. But it makes the real #1207 input, which always has a plan, unusable unless host facts impersonate workers.

Fix: apply the assignment gate only to actor-kind facts and contributions (`_ACTOR`, plus `assignment` when set). Gate host and owner facts on producer, clock and route. Add tests with unstamped boundary facts under a plan.

**2. The story's required legacy replay evidence is missing from the diff.**
The story requires "before/after reducer fixtures, including shared #522-style status windows and replay of the legacy result". `test_legacy_shared_board_windows_cannot_supply_child_effort` only asserts the v2 outcome. The 6×4,330 s = 25,980 s legacy figure is a comment, and no v1 reducer is called or compared. If `plan/delivery-checklist.md` retains this evidence, cite it. I did not see it. Otherwise assert the v1 output in the test.

## Material observations (not independently blocking)

- Many negative tests assert only `actual_ms is None`, for example `test_missing_pair_and_bad_endpoints` and the plan/clock mutation loops. They pass for any rejection reason, including an accidentally malformed fixture. Assert `reasons` on each.
- The spec F row "six shared rows, no child clocks" is tested only with children that have no facts at all. The children return None because boundaries are missing, not because of the shared-allocation logic. `consumers` is never read in `reduce.py`, so a child with its own clock and engagement, listed as a consumer of a root-owned row, would report complete effort that excludes that row. The design assigns this to the #1205 allocator through `effort_gaps`. Add a test pinning that contract, or a reducer guard.
- A single `precision="s"` or foreign-clock fact anywhere in the subtree sends the whole reduction down the error path. This makes `gross` and effort partial or unknown. The plan says "keep affected measures partial", and design E says to preserve independent valid dimensions. Over-broad but safe.
- Partial `parked`, `user_only` and `actual` carry `observed=None`. Design E asks for an independently labelled observed subtotal where one exists.
- Acceptance criterion "root work before and after children" is covered only by boundary windows. There is no root engagement row before or after a child window.

## Python 3.13 / Pydantic 2 checks

- `model_copy(update=...)` skips validation. Its use in `_within` and `_validate` is benign because only fields already validated on the source are compared.
- Frozen models are hashable and compare by field values, so `dict.fromkeys` deduplication of identical Facts and Contributions is sound.
- Strict mode rejects lists for tuple fields. The fixtures use tuples, so this is correct.
- `datetime // timedelta(milliseconds=1)` returns an int floor, which truncates sub-millisecond precision once. `epoch_ms` is correct for post-epoch values. Negative values are later rejected by `union` and `Nat`.
- `Context.quantize` at precision 40 with `1e-18` is valid for the Nat range. The `rstrip` formatting is correct (`"100."` becomes `"100"`).
- Reading `selected` and `effort` after the view loop in `workers` is correct only because `"inclusive"` is last. It is fragile.

## Verified by reading

- `union` and `difference` handle the cursor, half-open and touching cases correctly.
- Hand arithmetic for the spec F rows holds: 100/10/20/70 min; 30/10/20 min; 6/3/1 h; 6.5 agent-hours with concurrency 6.5; and 2 h Actual, 1 agent-hour and 0.5 for trailing CI. Parking and owner-block exclusions are clipped once. Child parking does not park the parent. Child CI and engagement count as in-flight work.
- Child `handoff_ack` and root `channel_ack` are not interchangeable, and each requires a causal, route-matched notification.

## Optional improvements

- Order two facts from the same producer by sequence across plan revisions. `_before` and the `streams` key `(plan, producer)` treat same-millisecond facts either side of a revision boundary as unordered.
- `missing_assignment` iterates every historical revision. A released or superseded assignment with no engagement keeps effort partial forever. Scope it to revisions or assignments still effective.
- `_validate` returns the first error found, so reason codes depend on input order. Sort evidence, or collect all reasons.
- `Reduction.get` raises `StopIteration` for an absent basis. Return None or raise a typed error.
- Split `_validate`, which is about 110 lines, into per-concern checks. Name the reason codes as constants.

Fix blocker 1 and supply or cite the legacy replay evidence, and this should be re-reviewable.
