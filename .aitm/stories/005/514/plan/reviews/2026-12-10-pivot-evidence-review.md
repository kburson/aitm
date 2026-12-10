I'll review the amendment against the local tree only, starting with the file digest and the retained-expansion path it names.

PASS

Digest: `c89257f9e632b2d42200bbf6bb358ac13bd6889661ecb28ec09029077ae4424d`
Base: `7ff10939b2574a99b857e339d0ce70a608f6bbce` (`refs/heads/codex/490-integration`)

The installed expand on a retained no-child reservation does surface the exact preflight reason. `expand` takes the held `_reservation` branch and calls `_check_request` before any mutation. The installed ports route that probe through `bound_attempt_check` and `installed_attempt_observation`. An expand probe is not a permitted post-delivery kind, so a verified delivery returns `PreflightOutcome.BLOCKED` with `verified-delivery-mutation-fenced` and no trip cause. `_check_request` passes that reason unchanged into `_hold`, and `GraduationService.result` stores it as the sole `CommandResult.evidence` entry. `ExpandedCommand` copies that command, including `evidence`. The later no-child text, "The expansion reservation was closed without a child.", runs only after preflight passes, so it does not replace the fence reason.

No other material issue in the amendment. The `--expansion abandon` control still matches `expansion_disposition` rejecting a missing child before an operation is built, and `source_guards` still blocks source eligibility while `expansion_child` is live. The abandon sentence matches the disposition-specific closeout refusal.
