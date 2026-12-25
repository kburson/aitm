---
story: 1449
level: "xpr"
artifact_path: ".aitm/stories/014/1449/design/repair.md"
schema: "aitm.review-response/v0"
role: "reviewer"
round: 2
agent: {"provider": "xai", "host": "grok", "model_id": "grok-4.7", "effort": "high"}
reviewer_session: "1449-design-xpr-01"
artifact_digest: "sha256:bdb7790147100a5cf781e23c6ce15b73390309da27612c15b0ca4ac7c02afbbd"
finding_ids: []
---
## Decision

accepted

## Original response

**ACCEPT**

Kind: design  
Digest: `bdb7790147100a5cf781e23c6ce15b73390309da27612c15b0ca4ac7c02afbbd`

## F1 — closed

The new “Exact repair observation” section makes the lost-response predicate decidable. The raw record is Status option ID, Owner revision text, and item version. Item version is only the raw item `updatedAt` timestamp. The record is separate from `observe` and `verified` and cannot clear pending work. The only accepted IDs are the mapped Backlog ID and the distinct pinned Dev ID, each with its corresponding name. Every path keeps the published Owner revision unchanged.

- No claim and mapped Backlog at the pinned item version: zero sends, no consume.
- No claim and pinned Dev at the pinned item version, after grant, expiry, writer, and exclusivity recheck: one consume, durable binding check, recheck, then one non-retrying SET of the mapped Backlog ID.
- Consumed Dev claim whose digest matches, with mapped Backlog, a changed item version, and current authority: observe only, publish, then recheck that same record.
- Every other case holds, with no resend, overwrite, or release of a stranded claim.

That is the required safety and recovery behavior. The earlier “One effect” wording is now constrained by this token and table.

## Open findings

None. Live refusal, unchanged writers, registration, and Core, expired-grant refusal, no generic setter or other fields, no receipt authority, no closure or hosted work, cooperative exclusivity, consume-before-send, isolated evidence on #1437 child 2, and leaving #1402 open remain consistent with the story and the supplied code. Fixture hashes and the failing baseline stay later proof obligations.