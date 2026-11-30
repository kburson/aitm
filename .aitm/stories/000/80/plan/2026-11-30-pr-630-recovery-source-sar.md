# Independent source acceptance for PR #630

FAIL
PR #630
base: 2f947994fb551dc51e56af78c1642909a9c21411
head: 058ae27f268343704330b5278cd693a8760f6f55
merge: 2f29834ae8de60feee19a73ddf29e11b1188de9e
tree: d2db3b2128db563f05540d325c1c7614de53d5d9
ordered_parents: 2f947994fb551dc51e56af78c1642909a9c21411, 058ae27f268343704330b5278cd693a8760f6f55

`_current_managed_capture` in `packages/aitm-core/src/aitm_core/verification/guards.py` treats `reversed(attempt.executions.values())` as newest-first and keeps the first current-generation `core.verify.local-pre-push` row. Folding a later phase in `_record_execution` rebuilds that map as `{**record.executions, fact.execution_id: history}`, which moves the updated id to the end. After execution A is prepared and started, execution B is prepared, and A then finishes `passed`, the order is B then A. The selector returns A and leaves B unread, so promote can store `CandidateAdmissionEvidence` for A's pass while B is still `prepared`, `admitted`, `started`, `cancel-requested`, or `uncertain`. `tests/unit/test_c79.py` only builds a dict whose newer id was inserted last, with no later update of the older id. `CandidateVerification.__call__` folds this same map from the story log before admission.

The newest current-generation pre-push has to be the run whose opening `prepared` event has the greatest story sequence, and that order has to survive later phase updates. Admit that row only when its last phase is `finished`, its outcome is `passed`, its candidate and proof match the open candidate, and the retained canonical capture still applies. A `prepared`, `admitted`, `started`, `cancel-requested`, `uncertain`, or non-passing `finished` row on that newest run must surface `candidate-capture-unavailable` and leave the story in Dev, with no older pass used in its place. Add an installed promote regression for this interleaving.

Closeout on this tree binds the review-entry admission to the verified delivery's reviewed source, activation capture, attempt, generation, repository, target, and base, and `VerifiedDeliveryProof` carries the approved transformation, including a merge tree distinct from `hosted_tested`. `tests/integration/test_c42.py` runs a real managed pre-push, production promote, that merge, a tampered proof that stays unpublished, and one atomic sign-off that replays after a cold restart. `tests/integration/test_c38.py` refuses a stale capture and a changed hosted subject. Epic and spike exits still use `evaluate_kind_guard`, advisory mode can still record a failing guard, and composed source stays `composed-source-provider-unavailable`. Hosted CI succeeded for runs 46465749199 and 46465749427. Linux counts are aitm-core 1373 unit and 117 integration (1490) and aitm-usage 1644 unit and 142 integration (1786). The packet lists 15 core and 4 usage integration cases over 10 seconds, from `test_c95.py::test_managed_selection_uses_exact_capture_without_successful_fallback_laundering` at 34.15s through `test_install.py::test_portable_supervisor_reaps_owned_service_across_controllers` at 10.65s. No added test creates a live GitHub issue or pull request. This review's UTC start, end, engagement or wait switch, and effort are Unknown.

REVIEW COMPLETE
