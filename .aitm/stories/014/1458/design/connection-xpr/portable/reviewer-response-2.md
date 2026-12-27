---
story: 1458
level: "xpr"
artifact_path: ".aitm/stories/014/1458/design/connection.md"
schema: "aitm.review-response/v0"
role: "reviewer"
round: 2
agent: {"provider": "xai", "host": "grok", "model_id": "grok-4.7", "effort": "high"}
reviewer_session: "design"
submitted_at: "2026-12-27T00:44:05Z"
artifact_digest: "sha256:760f20d6fee3955ec2c9053babb874600aa47eb265f2db8f2ec8beadaae54441"
finding_ids: ["F1", "F2", "F3", "F4"]
---
## Decision

revisions-requested

## Original response

REVISE

Subject SHA256 760f20d6fee3955ec2c9053babb874600aa47eb265f2db8f2ec8beadaae54441.

The execution contract closes live self-approval in prose, keeps the 14.1–18.8 hour cap, and keeps suppression when Route's exclusive flag is false. It still conflicts with the preserved Operator and Route.

F1. `Route._prepare` builds Effect and calls `Operator.permit` at send time. The contract also requires pre-signed permits only and no writer signing, and it says to use that Route. Name the launcher sequence that admits only an external permit, checks fingerprint equality, and rejects a live permit request.

F2. `Operator.consume` and `lookup` retain and return only a fingerprint. The contract requires the effect preimage, schedule identity and permit, while also saying the pending dispatch is in memory only. Commit those fields once in the owner-protected SQLite journal before exchange. Recovery reads that row. Memory holds at most a reference to it.

F3. `Operator.exchange` has no claim gate. A single in-memory dispatch does not refuse an unclaimed or replayed direct transport call. Require a consumed matching claim on every production send, including direct exchange, and preserve no retries and no redirects.

F4. The contract fixes the request digest as RFC 8785 SHA-256 of `[method, path, body]`. Route sets `effect.request` with `digest([method, path, body])`. Bind equality to that installed digest, or record that `digest()` is already RFC 8785. A second encoding splits permits and claims.

1458