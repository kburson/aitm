# #1151 managed delivery event capture design

Epic #1141 needs attributable, replayable evidence of the time required to deliver a task or an epic. Lost chat context and incomplete transcripts made timing inferred from voluntary markers unreliable. #1149 proved that a supervised native client can prevent request exposure and resume when its durable write fails. #1150 verified Git lease and exact readback against real disposable repositories. #1148 remains the integrated qualification run.

## Ownership and scope

Implement an opt-in producer and verifier in AITM Usage. The trusted workflow client enrolls a project, story, delivery cycle and assignment before starting a worker. It owns gate and handoff decisions. Core's accepted workflow and Done journal, qualified hosted CI runs, and independent review invocations remain separate authorities. A capture event can carry a bounded opaque source identity from those authorities. A client assertion or tool return code does not prove a hosted provider result or Core Done. The initial route exposes capture truth and source references to the pilot. Passing capture verification alone confers no production Actual eligibility.

Passive Codex hooks supply observational evidence. A supervised client can commit a declared request before exposing it and commit a scoped decision before forwarding it. The client supplies metadata from its configured launch or native event, keeps raw prompt/response and provider payload outside telemetry, and acknowledges forwarding separately. A collector cannot infer custody from a repeated request. Work already executing while a request is open retains its own interval and actor.

## Recording and recoverability

Use a producer-local SQLite transaction with FULL synchronization. Persist canonical event bytes, sequence, and stable event key together. Atomic validation under an immediate writer lock prevents replay drift and scope races. Replaying exact bytes returns the original record. Reuse with different bytes, an obsolete assignee or inconsistent state fails closed. Record an observed backwards clock and refuse to seal that stream. Capture timestamps at the workflow observation point in UTC including milliseconds. Consumers may derive intervals from boundary timestamps with provenance.

External actions have a durable intent before launch or forwarding and a distinct observed outcome. If the process dies after intent or after a provider acts but before acknowledgement, retain Hold with the intent pending. Publication replay is safe for immutable bytes and never re-executes actions. Recovery needs exact original evidence and an idempotent destination when forwarding a decision.

Conclude a managed window with a producer-owned checkpoint that pins scope, event count and digest through the terminal event. Read the expected checkpoint directly from the producer. Freeze and publish one immutable event and checkpoint bundle through the existing named-origin transport, an exact expected-head lease and byte readback. Detect unsupported schema, omitted middle or tail events, divergent bytes, unresolved intent, unclosed request, unbound epic child, and impossible ordering. A lost machine or compromised producer can destroy or misstate the original record.

## Measurement input

Preserve Backlog and Ready for Planning transitions, actual pickup, block begin/end and transfer, subprocess start/end by agent/tool/CI/reviewer role, Done evidence reference, and an epic's child delivery IDs and independently verified terminal digests. The calculator can exclude parking and user-only waiting, include tool and CI time, show reviewer work separately, and pin a child close when a child reopens. Production Actual, historical backfill and M6 Viewer remain separate.
