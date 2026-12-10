I'll re-read the amended JIT plan, the prior FAIL, and the accepted C85 leaf, then check stage-scoped closure against the owning interfaces.

**PASS**

The prior failure is closed. Stage-scoped closure and conditional deletion no longer depend on `ManagedOperation.RETIRE`.

`providers/managed.py` still verifies `RETIRE` only when the source ref is positively absent and the target base is unchanged, and that receipt still has no C84 deletion predicate. The amendment leaves that C80 contract in place. C85 instead adds `RetirementHost` in `managed/retire.py`, and a broker must `qualify` each stage before any mutation.

`ClosedPullRequest` is an exact scoped closed readback with effect attribution and does not require source-ref absence, so an abandoned close can be verified while the ref remains. An already closed abandoned PR advances from a qualified terminal observation with no new close. A delivered merged PR is observed and retained. `DeleteSourceRef` carries the full `HostControlProof` (`expected-oid` or `exclusive-writer`, plus continuous retention). `DeletedSourceRef` proves that the same dispatch enforced that predicate and that the source is absent. A bare missing ref, a stale OID, a changed incarnation, or a conditional refusal stays held. An uncertain transport response stays pending, and replay may reuse only the same effect identity under a qualified atomic fence.

That matches the accepted C85 proof: keep the merged PR and delivery mapping, close only the bound open abandoned PR, and delete only under a conditional hold. No remaining material contract gap.
