---
story: 1500
level: "xpr"
artifact_path: ".aitm/stories/015/1500/design/current.md"
schema: "aitm.review-response/v0"
role: "reviewer"
round: 1
agent: {"provider": "xai", "host": "grok", "model_id": "grok-4.7", "effort": "high"}
reviewer_session: "design"
submitted_at: "2026-12-29T13:58:19Z"
artifact_digest: "sha256:aae3701b965cbeb898307a380c37603b6c41fa915dc842c2a0125752fb2559fa"
finding_ids: ["F1", "F2"]
---
## Decision

revisions-requested

## Original response

REVISE

SHA256 aae3701b965cbeb898307a380c37603b6c41fa915dc842c2a0125752fb2559fa

F1: The probe fails admission when the artifact or approval is missing, which requires both. The normative rules and the amendment forbid a defect's own design and any placeholder. A reason-only exemption supplies applicability. Reconcile admission: persist the fixed reason, allow an affected-story reference, and refuse own design or a placeholder.

F2: The design keeps old histories free of synthesized exemptions. The amendment still requires every missing-evidence hold to name a recovery step. Open defects have no append-only way to record the reason before plan acceptance, JIT, or implementation start. Name that recovery.

The rest is feasible for this standalone story: one Core predicate, both origins, fail closed, investigations preserved, and no hosted-interface or tooling change.

END-1500