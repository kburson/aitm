VERDICT: FAIL

The plan matches the trunk order, v1 preservation, opt-in Core, idempotent close, cost-versus-estimate split, #522 zero-eligibility hold, and the 8% integration cap. Four boundary gaps can still produce wrong delivery or effort numbers while the written tests pass. Live #1210 proof is correctly a later hold, not a plan defect.

**Material**

1. **Internal child end (metrics.md B vs #1201, #1207).** Spec: an internal child ends at an acknowledged consumer handoff; only a customer-facing root ends at channel acknowledgment. The plan keys seal by project, root, cycle, and completion generation, and tests “root work before and after children,” but never defines the child’s own end. Counterexample: child gates pass and hand off at t=1h; root channel ack is at t=5h. Child Actual becomes 5h. **Fix:** per-story end = handoff ack for non-roots, channel ack for the root; add that fixture to `test_metrics_reduce.py` and close.

2. **Cross-clock order (metrics.md A vs #1201).** Spec: no arbitrary order across independent clocks; unsynchronized ties stay partial; producer sequence breaks ties only within one producer. `union(spans)` “sorts half-open endpoints” with no tie rule. Counterexample: actor A ends and actor B starts at the same nominal ms on different clocks; sort order decides overlap and can change effort or exclusive-ownership conflicts. **Fix:** if order is not established by one producer sequence or causal reference, mark the measure partial and do not sort into a total order.

3. **Conflict dispositions unnamed (#1201, #1205 vs metrics.md B, C).** “Parking conflict” and “equal split without evidence” are named tests without results. Spec: in-flight work during parking requires reconciliation and blocks a complete deduction; equal division is forbidden. An implementer can still emit numeric Actual or split children and satisfy a vague test. **Fix:** assert parking∩in-flight ⇒ Actual coverage partial/conflict, not a deducted total; assert equal split ⇒ child effort unknown and parent total conserved.

4. **Independent oracle misses the parallelism matrix (metrics.md F vs #1210).** The worksheet self-check is only reopen 30/10/20, parking 100/10/20/70, and one worker plus trailing CI. It does not have to show sequential 6h, three waves 3h, six-wide 1h, or 6.5 agent-hours with concurrency 6.5 before live use. Those cases are exactly where a bad actor-union still passes single-actor deduction tests. Epic exit “re-run F” can call the production reducer, which #1210 says must not be its own oracle. **Fix:** require the worksheet, with production interval code not imported, to match every spec F row, including engaged wall and concurrency, before live comparison.

**Optional**

- #1209 lists gross, gaps, parking, owner wait, Actual, and lanes, but not approval-to-report per grant id or separate board Dev-to-close and post-merge clocks (metrics.md B, epic Measures). Add them as labelled fields, not extra deductions.
- The 92% coverage floor is stronger than the spec; keep it from overriding the partial/unknown rules.
- Half-even examples (180 ms → 0.0000 h, 540 ms → 0.0002 h) and the inclusive/exclusive token examples match the spec. Preliminary 43.5h is already marked for re-estimate.
