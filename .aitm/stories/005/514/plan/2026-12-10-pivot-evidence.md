# C101 installed pivot and abandonment evidence

This fixture clarification applies to the accepted #514 JIT published at planning commit
`8a3de0686` in `plan/2026-12-10-jit.md`, at source base `7ff10939b2574a99b857e339d0ce70a608f6bbce`.
The same fixture continues to prove active Review trip demotion, human pivot, and direct abandonment as separate routes.

- Exercise the actual installed `expand` command with the canonical resolved reservation and the same owned active attempt.
  The pre-claim control records `second-expansion` and the configured trip destination.
  After verified C39/C41 delivery, require `verified-delivery-mutation-fenced` before any stop or demotion.
  The canonical reservation is still retained after no-child resolution. The installed route follows
  `expansion.expand`'s held-reservation branch and calls `_check_request` before a mutation transaction.
  `bound_attempt_check` returns the preflight, then `_hold` calls `GraduationService.result` and places
  its reason into `CommandResult.evidence`. The pivot route below uses a different command emission path.
- Exercise installed `pivot STORY --reason ... --scope-change ...` through a disposable PTY,
  with a clean cooperative human context and an open verified Review attempt.
  Require the installed command's typed `refused` result with only ordinary policy preflight evidence, unchanged planning tip and unchanged refs.
  Core returns the reason through an ephemeral `OperationResult`, and the installed CLI emits its `CommandResult`.
  Independently read the exact shared tip and graph after that refusal, build `pivots.pivot` using the
  same fixture inputs, cooperative human context and policy, and evaluate that operation with the registered
  read-only `admit_after_delivery_observation` predicate at the same verified snapshot.
  Require `PreflightOutcome.BLOCKED` with `verified-delivery-mutation-fenced` from this separate observation.
- Exercise installed `abandon` on the same bound active attempt, using exact custody and a valid reason.
  Require the disposition-specific `Verified delivery requires the dedicated closeout route.` with unchanged planning and code state.
- A pivot with `--expansion abandon` requests disposition of a linked expansion child.
  `rules/trips.py::expansion_disposition` rejects it before mutation when the canonical reservation resolved without a child.
  `machine/source_guards.py` excludes a live expansion child from source eligibility.
  If the test exercises this option as an additional control, it checks the distinct no-child refusal.
  The ordinary PTY pivot exercises the Core mutation fence.
  Direct abandonment exercises its disposition check for verified delivery.

All Core source, provider boundaries, acceptance cases and effort limits remain as specified in the accepted C101 row.
