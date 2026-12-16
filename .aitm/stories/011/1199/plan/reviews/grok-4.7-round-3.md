VERDICT: FAIL

The plan is sequenced against the twelve-story graph, preserves v1, and separates clocks, effort, and money. The gaps below are boundary errors an implementer can ship while every named fixture still passes. Real-run proof is correctly deferred to #1210 and is not a plan defect.

**1. Parent parking and user-only waits are aggregated at the wrong scope.** #1201 says to compute parked and user-only unions “across the whole active subtree.” Spec B defines P as root Backlog and Ready intervals only, and says child parking never parks the parent. Q is blockage of that scope’s owner. F, not P, is the subtree union.

Counterexample: parent cycle [0, 100) with continuous parent engagement and a child parked on [0, 10). Spec Actual is 100 minutes. A subtree union of parking yields 90. A second case: the parent owner is not blocked, the child is user-blocked on [0, 30), and nobody is in flight. Spec does not deduct that from the parent. Subtree Q does. Spec F and the #1210 worksheet only use root parking [0, 10) and root approval [5, 40), so they will not catch either miss. The worksheet’s “root parking first” rule also disagrees with the reducer text.

Fix: in #1201, take P and Q from the scope owner only. Use the subtree solely for F. Add both counterexamples to the reducer tests and to the #1210 worksheet gate.

**2. A session may change stories without a prospective revision.** Spec A allows a child or an ownership change only through an acknowledged prospective revision. Other late work is a gap. Story #1202 requires detecting a session switch. #1202’s capture task instead says to end one binding and enroll the next.

Counterexample: a session bound to story A starts work on story B with no revision. The plan can record B as enrolled. The spec rejects those actions and must not give B a verified window.

Fix: quarantine the switch unless a pinned revision covers it at the effective time. Assert one gap and no verified Actual for B.

**3. Core closeout wiring imports an optional package.** The global constraints forbid a Core import of an extension and require Core to run with optional packages absent. #1207 puts the #1202 host callback in `C/cli/dispatch.py` and `deliver.py`.

Counterexample: a Core checkout without Usage fails import or skips enrollment silently, so pickup never becomes an explicit gap.

Fix: keep `Journal` and `Observer` injection on the #1200 ports. Register the Usage adapter outside Core. Test Core with the adapter absent: timing disposition is unsupported, and v1 Close still works.

Optional: state that a subscription charge stays unallocated and is never board Cost. Give cache-creation and included-reasoning fixtures a once-only count per provider. Assert the sequential (6 h, 6 agent-hours) case in #1201, not only in the #1200 golden bytes.
