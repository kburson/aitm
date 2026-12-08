FAIL

PR: 1068
base: 19bb4ec49a0711ad2fec9bb3e4642079334b654b
head: 7facae015ea92665ad1acea9f7aeaee55f38fd22
merge: 189f539807b6defaeb68d44b9330a141793b2da1
tree: 8275beee21998fb7f12751f2b7a9cdc7348d065f
ordered_parents: 19bb4ec49a0711ad2fec9bb3e4642079334b654b, 7facae015ea92665ad1acea9f7aeaee55f38fd22

Finding 1 — high. `RetirementAuthority.resolve` can clear a dependent without binding the proof to the parent and custody it just authorized. `admission_preconditions` rejects a stored admission unless `admitted.parent == parent` and `admitted.custody == custody`. `resolve` never does. It only checks `proof.parent == admitted.parent` after `_checked_parent` has attested the caller’s parent argument.

Trace. Admit story 235 at parent head H1 with custody C1. The branch is later observed at head H2 (same source and incarnation). Call `resolve(key, P_H2, dependent, C2, proof, verify)` where `proof.parent` is still H1. `_checked_parent` passes because the observer echoes H2. The proof matches the stored H1 admission, so the H2 request is accepted. `C2` is not compared with `admitted.custody` or `admitted.resolution_custody`. If `verify` returns true, the admission is published as resolved. `readiness` then sees `resolution is not None` and can return `ready` for the H2 fence. That drops the old parent while the evidence still names a different head. The same hole lets a second authorized custody finish a mark left by the first: once `resolution_custody` is set, the retry path skips the mark and does not require the caller’s custody to be that mark.

Paths: `packages/aitm-core/src/aitm_core/managed/retirement_fence.py` (`resolve`, contrasted with `admission_preconditions` and `readiness`); parent equality in `IncarnationRecord.check_claim_scope` checks source and incarnation only, so one slot may store admissions and a fence at different heads.

What holds. Fence and admit share the C81 slot and CAS. A fence blocks a new admission. The same admission may be replayed. Append-only history, two-step resolution, settled branch receipt, external story, and host-control holds match the tests in `packages/aitm-core/tests/unit/test_c84.py`. Those tests cover all three routes, both race winners, restart, stale incarnation, and incomplete host routes. They never resolve with a parent head or custody other than the admission’s. No host ref is deleted in this leaf. The hosted receipt is for this tree; it does not exercise this mismatch.

REVIEW COMPLETE
