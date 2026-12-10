I'll review PR #1130 against the accepted JIT, Core plan, and the exact patch, using only read-only file access.

**FAIL**

Reviewed tree: `479b84b1601b08f1025a22d9cf6b62a93afb58f9` (PR #1130, base `5807dfb04b1461e3c8bd1a7ba6acca4ae9eea93f`, head `da87f23f11b2f7c1c43ce9794f93895a70438429`, tested merge `b88440e8a6689a9bd2c50a52648b653affd44b31`). The trusted verifier reports CI pass for that tree. This source review does not.

Material finding: a composed basis cannot pass independent review revalidation. `CandidateVerification.__call__` supplies the typed receipt (`packages/aitm-core/src/aitm_core/verification/guards.py`, the `candidate_guard(..., composed=composed)` call). `_qualify_retained` calls `candidate_guard(basis, provider.local, provider.hosted)` with no receipt (`packages/aitm-core/src/aitm_core/reviews/activation.py`, around the review recheck). For `source_proof == "composed"`, that returns `composed-source-provider-unavailable` before local or hosted proof is considered. The same basis provider is used for Dev and review, so a qualified composed Dev exit cannot be rechecked as its own review gate.

`packages/aitm-core/tests/integration/test_c86.py` `test_dev_exit_uses_the_exact_accepted_component_proofs` never calls that review path or a C41 merge admission. It only checks the Dev candidate guard (pass, missing provider, local pending, hosted pending, stale base, wrong ref, stale incarnation, binding drift).

The other required behavior is present in source: nonempty exact nested-target composition and first-parent reconciliation in `reconcile_history` (`composed_source.py`), child receipts through `pin_aggregate_scope` / `read_delivery_proof` (`_components`), recorded versus foreign bootstrap, clean refreshed upstream, holder/custody and snapshot checks in `observe_composed_source`, a string label rejected in `candidate_guard`, and `composed_source` omitted when absent on `GuardEvaluated` so older evidence still loads. The positive fixture ref is `refs/heads/nested/epic/upstream`, with trunk and sibling rejected.
