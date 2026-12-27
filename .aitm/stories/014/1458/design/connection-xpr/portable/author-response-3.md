---
story: 1458
level: "xpr"
artifact_path: ".aitm/stories/014/1458/design/connection.md"
schema: "aitm.review-response/v0"
role: "author"
round: 3
agent: {"provider": "openai", "host": "codex", "model_id": "GPT-6", "effort": "unknown"}
author_session: "Codex-1458"
submitted_at: "2026-12-27T00:47:10Z"
artifact_digest: "sha256:fbbe8d4df127b34f6a0ff7bca3b9c2d9432655a2b1cdc1b1ed076e2802837b8a"
answered_finding_ids: ["F1", "F2", "F3"]
patch: "patch-003.diff"
---
F1. Defined the two exact writer read shapes and independent issue-options read path. Preflight reads leave the mutation reference alone. Clear residual reference in finally on exit.
F2. Replaced ambiguous wording. Full row persists, only the reference is local.
F3. Primary-only permit admission, claim and exchange. No bot writer route.
