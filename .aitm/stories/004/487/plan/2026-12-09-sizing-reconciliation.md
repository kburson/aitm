# EP18 estimate and size reconciliation

Recorded December 9, 2026 after closeout. Values are implementation agent-hours. Original values come from the published plans or story header. Retrospective values use the accepted scope, relevant Core estimates, and the planned verification and review burden. They are excluded from calibration of original forecasts. The board Size is S for these bounded Core leaves, consistent with the Core ledger’s two-to-four-hour leaves. Partial Actuals were excluded from sizing.

| Issue and plan | Estimate | Size | Provenance and rationale |
| --- | ---: | --- | --- |
| [#1082](../../../010/1082/plan/2026-12-08-spike-binding.md) | 4.0 | S | Retrospective. Branchless holder history, exact source and lease identity, installed JIT and rework fences, and competing-claim tests. |
| [#1083](../../../010/1083/plan/2026-12-08-spike-execution.md) | 4.0 | S | Retrospective. Exact capture and plan checks, single-use admission, selected-lane execution, and authenticated effectiveness readback. |
| [#1084](../../../010/1084/plan/2026-12-08-spike-review.md) | 4.0 | S | Retrospective. Typed validation and installed independent review activation, with replay, guard, and clock qualifications. Comparable to the Core C38 estimate. |
| [#1085](../../../010/1085/plan/2026-12-08-spike-closeout.md) | 3.5 | S | Retrospective. Archive-specific delivery evidence, atomic sign-off, and cold replay use the landed Spike review evidence and existing close paths. Comparable to the Core C39 estimate. |
| [#1089](../../../010/1089/plan/2026-12-08-local-pickup.md) | 3.5 | S | Retrospective. Local-only C16/JIT eligibility, shared promote and explain proof, and installed coverage of profiles with and without declared preparation. |
| [#1090](../../../010/1090/plan/2026-12-08-local-review.md) | 3.9 | S | The accepted plan’s implementation estimate, conditional on the #1089 landing. |
| [#1091](../../../010/1091/plan/2026-12-08-local-closeout.md) | 3.9 | S | The preliminary estimate retained in the accepted plan, conditional on the #1090 frozen-effect reader and scoped local actions. |
| [#1113](../../../011/1113/plan/2026-12-08-cli-compat-c29.md) | 2.0 | S | Retrospective. One parser alias reuses the duplicate handler; the plan includes focused parser cases, a production witness, and installed qualification. |
| [#1114](../../../011/1114/plan/2026-12-08-cli-compat-c28.md) | 2.0 | S | Retrospective. Two routes reuse the installed transition handler; the plan includes prefix and argument-order coverage and an installed witness. |
| [#1121](../../../011/1121/story.md) | 2.5 | S | Original story header estimate and size. |

[Core estimate and scope ledger](../../../000/2/plan/2026-11-26-core-mini-epic-ledger.md)
