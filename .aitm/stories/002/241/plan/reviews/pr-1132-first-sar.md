I'll review PR #1132 read-only against the named commits, verifier, Core selection, and the accepted JIT. First I'll load the review procedure and those source documents.

The plans and CI pins are loaded. Next I’ll read each production change in the patch against the C88 decision, ordered-effect, and hosted-application requirements.

**FAIL**

Reviewed tree `4fff532fdeb6e9d1f883b226daa6c4bdcc5db1b3` (tested merge `1eec81b4157b4c11f46c5f4851a7f7b6342ac17a`, head `031f8d36ee629c9878068ef96d740b9e39676348`, base `0973095989cfb101f95d02d3650e32c89e4ac1ea`). The trusted verifier and Core selection match those coordinates and report pass. This review accepts that CI evidence and judges source against the accepted C88 plan, decision order, ordered-effects subplan, and hosted-application subplan.

**Material finding**

`packages/aitm-core/src/aitm_core/managed/operations.py`, `admit_governed_operation` (the `PushManagedSource` branch, about lines 395–408), never applies the dual-role write policy to `RefreshManagedSource`. `_grant_source_write` (about lines 355–372) maps route `refresh` to `refresh-source` and calls `approve_source_write`, but that helper is only reached for `PushManagedSource`. A scoped refresh can therefore be admitted and sent with no explicit refresh grant, including on a `reviewed-target`, `owner-work-target`, or `unknown` ref. The decision order requires a distinct explicit grant for integration-source refresh and forbids inferring a free write from an unknown role. `approve_source_write` (about lines 73–79) itself matches that policy. `tests/unit/test_c88_policy.py`, `test_governed_writes_require_exact_authority_for_both_ref_roles`, only calls the helper, so the qualified Core node does not observe the unwired refresh route.

The other touched production paths were reviewed against the same plans: typed ordered provider requests and scoped observation, local pre-push reuse of the current candidate gate, protected-default ordering and separate repair readiness, retained XPR with fresh CI and bytes-stable absent C41 application/claim fields, same-marker merge refusal and retry, authorization-epoch advance on push and retarget readback, and hosted claim publication plus attributable closeout. Those did not add a second material defect.
