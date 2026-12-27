---
story: 1458
level: "xpr"
artifact_path: ".aitm/stories/014/1458/design/connection.md"
schema: "aitm.review-response/v0"
role: "reviewer"
round: 1
agent: {"provider": "xai", "host": "grok", "model_id": "grok-4.7", "effort": "high"}
reviewer_session: "design"
submitted_at: "2026-12-27T00:41:28Z"
artifact_digest: "sha256:d11c9f87119c432a56409743c3eaeca4d45de7a9a0b372e4cb5b2afba4bf616c"
finding_ids: ["F1", "F2", "F3", "F4", "F5", "F6", "F7"]
---
## Decision

revisions-requested

## Original response

REVISE

Subject SHA256 d11c9f87119c432a56409743c3eaeca4d45de7a9a0b372e4cb5b2afba4bf616c.

Claim-before-send, a single exchange attempt, and the 14.1–18.8 hour connection cap can stand. The sketch breaks installed authority and the #1458/#1465 failure rules. Later qualification is outside this stage.

F1. Effect has neither a field constructor nor frozen dataclass semantics. The shown call and `asdict` fingerprint cannot form a stable permit, and a mutable effect can diverge after signing.

F2. `self.active()` mismatches the Protocol arity and its result is discarded. `check()` is undefined. `installation()` and `current()` never run. `exchange` uses `self.actor` with no equality check against the permitted actor and destination. Revocation and pinned inputs have no execution gate.

F3. `_prepare` and `_send` are nested on Operator and call `self.operator`. The writer assembles Effect and `refresh()`; `permit` signs that writer value. `prior` has no independent Route read. Owner and reader key checks are absent. `observe()` is unused.

F4. `consume` keeps key to fingerprint only. Owner-protected SQLite claim preimage and receipt retention are absent, so restart cannot prove attribution or current state.

F5. Any `exchange` exception becomes `TimeoutError`, including a definite denial. A normal return completes the write with no signed receipt and no fresh observation.

F6. `exchange` has no claim check, so a direct call sends unclaimed. `exclusive` defaults false, so nonconditional effects skip suppression, immediate readback and audit. The caller picks the logical key. Request identity is an unspecified digest of method, path and body.

F7. Permit binding omits generation, lease, subject and published basis. The send path has no absence-only Size/Estimate rule, one-field sequencing, four-effect cap, conflict stop, configured Close, or missing-session refusal.

1458