---
story: 1458
level: "xpr"
artifact_path: ".aitm/stories/014/1458/design/connection.md"
schema: "aitm.review-response/v0"
role: "reviewer"
round: 3
agent: {"provider": "xai", "host": "grok", "model_id": "grok-4.7", "effort": "high"}
reviewer_session: "design"
submitted_at: "2026-12-27T00:46:55Z"
artifact_digest: "sha256:072ced6bce3b40c1221bfe81d7b22918606adb95406bc4c1e4302445a9e2a6c8"
finding_ids: ["F1", "F2", "F3"]
---
## Decision

revisions-requested

## Original response

REVISE

Subject SHA256 072ced6bce3b40c1221bfe81d7b22918606adb95406bc4c1e4302445a9e2a6c8.

External permit lookup, the synchronous full-row claim, installed `source.digest`, and the 14.1–18.8 hour cap can stand. The exchange rule still blocks the installed Route order.

F1. `Route.check` calls `exchange` for `GET repos/...` and `POST graphql` before `consume` and again after it. `issue_options` can add further calls. The new rule denies an exchange with no armed reference and destroys that reference on every attempt, including failure. Pre-consume check dies with no claim. A post-consume read spends the only mutation reference, so the real write is denied. Treat those installed calls as enumerated reads that leave the reference armed. Consume it only in the one mutation exchange after Route's post-consume validation.

F2. The execution contract still says the pending dispatch is in memory only, while point 2 commits the full row synchronously. Restrict the memory words to the invocation-local reference. Keep the owner-protected SQLite row, shared across invocations, and keep recovery from arming a send.

F3. A permit for the bot matches the exchange actor rule and can write. Admit mutation permits only for the selected primary. Keep the bot on `observe` only.

1458