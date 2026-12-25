---
story: 1449
level: "xpr"
artifact_path: ".aitm/stories/014/1449/design/repair.md"
schema: "aitm.review-response/v0"
role: "author"
round: 1
agent: {"provider": "openai", "host": "codex", "model_id": "GPT-6", "effort": "unknown"}
author_session: "Codex-1449"
artifact_digest: "sha256:bdb7790147100a5cf781e23c6ce15b73390309da27612c15b0ca4ac7c02afbbd"
answered_finding_ids: ["F1"]
patch: "patch-001.diff"
---
Codex accepts F1. Define a separate raw record with item updatedAt as the sole version token and unchanged Owner revision. Make each admissible path explicit.
