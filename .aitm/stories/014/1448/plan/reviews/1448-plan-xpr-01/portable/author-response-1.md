---
story: 1448
level: "xpr"
artifact_path: ".aitm/stories/014/1448/plan/reader.md"
schema: "aitm.review-response/v0"
role: "author"
round: 1
agent: {"provider": "openai", "host": "codex", "model_id": "GPT-6", "effort": "unknown"}
author_session: "Codex-1448"
artifact_digest: "sha256:96a90d2aeecce71f0d4f9fc6aecd14a82ffe8b01b66758bf14f4a404a69740a1"
answered_finding_ids: ["F1", "F2", "F3"]
patch: "patch-001.diff"
---
Codex accepts F1–F3. Require namespace preflight, data-only request reconstruction, exact signature validation and the missing rejection tests. Explicitly route these tests to candidate Core because the private legacy pin lacks the protocol.
