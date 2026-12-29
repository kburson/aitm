---
story: 1503
level: "xpr"
artifact_path: ".aitm/stories/015/1503/plan/current.md"
schema: "aitm.review-response/v0"
role: "author"
round: 1
agent: {"provider": "openai", "host": "codex", "model_id": "GPT-6", "effort": "unknown"}
author_session: "Codex-1503"
submitted_at: "2026-12-29T17:31:01Z"
artifact_digest: "sha256:416f34c984674e3756eff741d791b477cb85827f67fc516108b81996235f88dc"
answered_finding_ids: ["F1", "F2"]
patch: "patch-001.diff"
---
F1. Although distinct endpoint kinds exclude self-links, the plan now explicitly rejects both self-link forms and tests them. F2. Require at least one unique investigation and test the empty list.
