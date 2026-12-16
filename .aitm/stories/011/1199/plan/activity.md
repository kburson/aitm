# Epic #1199 live activity

Pickup 2026-12-16T12:42:25.358Z · cutoff 2026-12-16T13:13:34.125Z · partial coverage

Gross elapsed 0.5191 h · cumulative observed effort 0.3572 agent-hours · engaged wall 0.2564 h · overlap 0.1008 agent-hours

| Scope | Actor | First task UTC | Task envelope s | Observed agent s | Tool waits s | Cached input | New input | Output |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 1199 | coordinator | 2026-12-16T12:42:25.358Z | 1868.534 | 713.917 | 1154.588 | 13691089 | 137150 | 21841 |
| 1200 | worker-1200 | 2026-12-16T12:44:46.561Z | 1320.353 | 571.838 | 748.514 | 5113309 | 85618 | 18035 |

Gross elapsed runs from the owner-request task start to the cutoff, including waits. Final delivery acknowledgment remains open. Each Codex session contributes bounded harness response intervals from task start or last tool return to tool invocation or task completion. Tool round trips, inter-turn gaps and unfinished response intervals contribute no effort. These observed intervals can include model scheduling latency. Missing intervals stay unclassified.

Sum each actor’s interval union for cumulative effort. Union all actors together for engaged wall. Their difference is overlap, not proven savings. Coordination is counted once under #1199. New input subtracts cache reads from total input per response. Output includes reasoning. For independent Grok reviews, count first token through turn end with tools disabled. Grok separates cache reads from new input. Billing is unverified.

[Interval and token evidence](activity.json) uses UTC epoch milliseconds and cached, new, output token triples. Open task envelopes end at the last observed event. This bootstrap observation is partial and ineligible for calibration.
