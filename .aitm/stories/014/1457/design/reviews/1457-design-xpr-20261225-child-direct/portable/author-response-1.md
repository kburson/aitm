---
story: 1457
level: "xpr"
artifact_path: ".aitm/stories/014/1457/design/delivery.md"
schema: "aitm.review-response/v0"
role: "author"
round: 1
agent: {"provider": "openai", "host": "codex", "model_id": "GPT-6", "effort": "unknown"}
author_session: "Codex-1457"
artifact_digest: "sha256:19fcd4bec9b80c5d27586f044b04d644af954d4660a362307f70d9e57c40a0b0"
answered_finding_ids: ["F1", "F2", "F3"]
patch: "patch-001.diff"
---
F1: bind the exact tuple and recheck at send. F2: require every operation, with the same change gate for each. F3: explicitly require signed independent reads and receipts, missing-proof refusal, no resend and no out-of-scope change.
