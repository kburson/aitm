---
story: 1458
level: "xpr"
artifact_path: ".aitm/stories/014/1458/plan/connection.md"
schema: "aitm.review-response/v0"
role: "reviewer"
round: 1
agent: {"provider": "xai", "host": "grok", "model_id": "grok-4.7", "effort": "high"}
reviewer_session: "plan"
submitted_at: "2026-12-27T00:51:08Z"
artifact_digest: "sha256:1dc5e73051d186f1ece2b822b1038ddbf1f7ba3b821b9df78d5ce225d7a59bda"
finding_ids: ["F1", "F2", "F3", "F4", "F5"]
---
## Decision

revisions-requested

## Original response

REVISE

SHA256 `1dc5e73051d186f1ece2b822b1038ddbf1f7ba3b821b9df78d5ce225d7a59bda`. This accepts nothing for implementation. Design `fbbe8d4df127b34f6a0ff7bca3b9c2d9432655a2b1cdc1b1ed076e2802837b8a` needs its own review. Hosted work and qualification stay out of scope.

F1. Schedule trust binding is ambiguous. Pin the owner, reader, and verifier public keys outside the schedule. Limit the schedule to destination, selectors, journal identity, command pins, and the other listed operational fields. A schedule that carries reader trust keys selects its own trust root.

F2. Freeze the installed verify preimages. Permit input is `digest(["permit", fingerprint, expires])`. Read input is `digest(["read", pin, value])`, where `pin` is `digest([asdict(destination), operation, reader, request, nonce])`. Apply new versioned domains to the schedule and to verifier facts. `Operator.verify` has to return true for those exact Route inputs.

F3. Add a missing-session refusal test on configured Close. Keep the legacy pilot guard installed and unreachable. Stop and record the trace if a required send enters a pilot-only path.

F4. Limit Size and Estimate initialization to four absence writes for the approved pair. An equal value with no claim sends nothing. A claimed equal value needs an independent receipt. Hold conflict, partial, and ambiguous results. Add tests for a fifth write and for a claimed equal with no receipt.

F5. Bound the mounted entry to the first parent and its one leaf. Require all fourteen adoption checks for each subject. Leave Blocked-By and dependency links unchanged. Keep Core as the publication and terminal authority.

The preloaded permit bundle, synchronous single-insert claim, primary-only mutation exchange, classified repository and schema reads, and disconnected synthetic proofs match the installed Route and the #1458 execution contract.

1458