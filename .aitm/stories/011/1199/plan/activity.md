# Epic #1199 live activity

Pickup 2026-12-16T12:42:25.358Z · cutoff 2026-12-16T13:58:57.922Z · partial coverage

Gross elapsed 1.2757 h · cumulative observed effort 0.4954 agent-hours · engaged wall 0.3862 h · overlap 0.1092 agent-hours

| Scope | Actor | First task UTC | Task envelope s | Observed agent s | Tool waits s | Cached input | New input | Output |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 1199 | coordinator | 2026-12-16T12:42:25.358Z | 4592.339 | 919.843 | 3672.462 | 18810918 | 150970 | 26631 |
| 1200 | worker-1200 | 2026-12-16T12:44:46.561Z | 3551.961 | 650.51 | 2901.45 | 6554989 | 90327 | 19437 |
| 1200 | review-1200-1 | 2026-12-16T13:53:49.331Z | 4.826 | 1.408 | 0.0 | 1536 | 42977 | 222 |
| 1200 | review-1200-2 | 2026-12-16T13:54:28.631Z | 215.125 | 211.67 | 0.0 | 8832 | 30793 | 14598 |

Gross elapsed runs from the owner-request task start to the cutoff, including waits. Final delivery acknowledgment remains open. Each Codex session contributes bounded harness response intervals from task start or last tool return to tool invocation or task completion. Tool round trips, inter-turn gaps and unfinished response intervals contribute no effort. These observed intervals can include model scheduling latency. Missing intervals stay unclassified.

Sum each actor’s interval union for cumulative effort. Union all actors together for engaged wall. Their difference is overlap, not proven savings. Coordination is counted once under #1199. New input subtracts cache reads from total input per response. Output includes reasoning. For independent Grok reviews, count first token through turn end with tools disabled. Grok separates cache reads from new input. Billing is unverified.

[Interval and token evidence](activity.json) uses UTC epoch milliseconds and cached, new, output token triples. Open task envelopes end at the last observed event. This bootstrap observation is partial and ineligible for calibration.
