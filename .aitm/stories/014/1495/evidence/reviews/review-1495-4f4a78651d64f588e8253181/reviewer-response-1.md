---
story: 1495
level: "xpr"
artifact_path: ".aitm/stories/014/1495/design/current.md"
schema: "aitm.review-response/v0"
role: "reviewer"
round: 1
agent: {"provider": "xai", "host": "grok", "model_id": "grok-4.7", "effort": "high"}
reviewer_session: "design"
submitted_at: "2026-12-29T02:48:56Z"
artifact_digest: "sha256:e4b5ecf2cc969c5f70bff8733e85fbe1f238bda8e3d2566263448f822490345a"
finding_ids: []
---
## Decision

accepted

## Original response

ACCEPT

Blocking findings: none.

Scope is three instruction files: root `AGENTS.md`, `CLAUDE.md` importing `@AGENTS.md`, and `docs/agent-workflow.md`. They route new Codex and Claude sessions to installed AITM from intake through verified delivery. JIT command text covers explicit-anchor reads, `--refresh` for current state, scoped operator connections for hosted mutations, drift and authority holds, and recovery. Release acceptance stays with the user. Proof is two fresh sessions in separate worktrees, one shared safe read-only planning task, tool evidence, and unchanged trees. Dependencies, rank, independent review, evidence, CI, and agent sign-off stay in force. Preservation checkouts and legacy writers stay outside this path. No new tooling, runtime, policy, or automation work.

SHA256 e4b5ecf2cc969c5f70bff8733e85fbe1f238bda8e3d2566263448f822490345a

END-1495