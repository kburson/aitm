# Event measurement and record keeping research plan

## Outcome

Establish an authoritative, durable record of agent activity for new work. Use the retained history to test explanations for incomplete records. Historical gaps are an accepted project constraint. Preserve previously published evidence and its original measurement basis, and leave unsupported delivery time Unknown.

The approved delivery definition stays in [the original design](../design/actual-delivery-time-design.md). The production calculation and board cutover depend on the qualified event design. [Draft PR #1142](https://github.com/kburson/aitm/pull/1142) is research input. Its dry run found 478 matched completed items without qualified new delivery timing, including 393 with existing numeric Actuals.

## Lead hypothesis

The owner suspects that manual capture is the main source of missed measurements. While developing Core, teams have often driven delivery from chat and project directives rather than invoking the installed Core workflow. A handoff, context expansion, or compaction can remove or weaken those instructions before the agent writes the next timing event. Treat this as the leading theory to test. An incomplete history alone cannot establish which cause applied.

Compare otherwise equivalent manual and installed-Core deliveries under fresh and deliberately replaced context. Give both arms the same starting story, workflow script, required event inventory, and tool availability. Use disposable fixtures and independent boundary notes. Preserve evidence of whether Core was invoked. A manual-only omission after context loss supports the theory. A missing Core-sourced event with a healthy producer, or a complete manual run under the tested conditions, narrows or challenges it. Separate lifecycle events that Core can own from user dependencies and review events that still require an explicit producer.

## Spikes

| Spike | Evidence to produce | Research budget |
| --- | --- | ---: |
| [#1143](../../1143/plan/2026-12-10-spike.md) Trace where delivery time evidence went missing | A source-to-projection gap inventory with named failing boundaries, at least one positive control, evidence strength per example, and a shortlist of failures that can be reproduced prospectively. Historical gaps may remain unresolved. | 3.0 h |
| [#1144](../../1144/plan/2026-12-10-spike.md) Prove which delivery events the harness can observe | A supported-surface and event-authority matrix backed by exact controlled observations, a recommended block/unblock protocol, and an explicit list of signals that remain unavailable. Turn silence never qualifies as a user block. | 4.0 h |
| [#1145](../../1145/plan/2026-12-10-spike.md) Test durable event recording, acknowledgements, and replay | A reproducible fault matrix, exact acknowledgement and recovery sequence, and evidence that the independent checkpoint detects a lost tail. Recommend the smallest durable design or record the failure that prevents choosing one. | 4.0 h |
| [#1147](../../1147/plan/2026-12-10-spike.md) Test event ownership across handoffs and parallel work | An independently checkable identity and ownership contract, reproducible examples of correct joins and held conflicts, and handoff/epic binding requirements for the next design. Use simple fixture arithmetic only to check the expected timeline. | 3.0 h |
| [#1148](../../1148/plan/2026-12-10-spike.md) Qualify prospective delivery event capture on a controlled pilot | A signed-off or explicitly held pilot report, exact retained evidence, and the requirements for production instrumentation and the calculation engine story. Qualifying a fixture alone does not qualify the live harness. | 4.0 h |

The first four spikes, #1143, #1144, #1145, #1147, can run in parallel. The prospective pilot, #1148, depends on findings from all four. The five timeboxes total 18 research hours using the board's current clock estimate basis. Production and epic orchestration sizing follow research.

## Decisions after the spikes

1. Review which hypotheses were supported, rejected, or left inconclusive. Require a reproducible example or an explicit source limitation for each conclusion.
2. Approve an event contract covering source ownership, stable story and request identity, exact lifecycle and user-block boundaries, handoffs, durable acknowledgement and replay, and independent capture checkpoints. Define how a missing event is surfaced and recovered after restart.
3. Qualify the agreed capture flow on enrolled new work before trusting Complete. A pilot hold leaves production instrumentation and calculation open. Verified gaps in an enrolled stream are capture faults. Historical gaps and capture faults remain separately identifiable.
4. Scope production instrumentation and the calculation engine from the accepted findings. Build story delivery time and additive epic rollups on the qualified record. Use the approved Backlog, Ready for Planning, and user-only wait deductions. Dry-run any later board cutover independently. Preserve reviewer attribution and per-turn cost for M6 Viewer #247.

Each spike delivers sanitized findings and reproducible evidence within its timebox. Temporary fixtures and draft candidate code are available for experiments. Research does not change live timing values.
