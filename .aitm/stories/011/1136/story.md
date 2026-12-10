---
schema: "aitm.story/v0"
id: 1136
title: "[Core] Supply qualified installed hosted phase ports"
kind: "story"
state: review
issue: "https://github.com/kburson/aitm/issues/1136"
parent: 490
children: []
blocking: [513]
blocked-by: [242]
created: "2026-12-10T09:34:23Z"
updated: "2026-12-10T10:11:16Z"
last-branch: "planning"
last-worktree: "/Users/kpburson/projects/aitm-workspace/planning"
estimate: {"agent-hours": 2.5, "size": "S"}
priority: "P1"
origin: ".aitm/stories/004/490/plan/2026-12-10-phase-prerequisite.md"
files: {"draft":null,"events":"events.jsonl","design":[],"plan":["plan/2026-12-10-jit.md","plan/2026-12-10-jit-acceptance.json","plan/reviews/2026-12-10-jit-review.md","plan/pr-1137-test-candidate.json","plan/2026-12-10-test-admission.md","plan/pr-1137-initial-verifier.json","plan/pr-1137-initial-core.json","plan/reviews/pr-1137-initial-source-acceptance.md","plan/reviews/pr-1137-initial-source-acceptance.json"],"attachments":[]}
expansions: []
trips: []
design-acceptance: {"mode": "owner-directed-manual-inheritance", "parent": 490, "design_sources": [2], "scope_entry": "qualified installed hosted phase ports", "evidence": ".aitm/stories/004/490/plan/2026-12-10-phase-prerequisite.md"}
---

# [Core] Supply qualified installed hosted phase ports

Supply qualified port context to the existing installed lifecycle, review, verification and authored closeout handlers required by #513. Select the existing committed, enabled provider and bind the authenticated phase invocation to the active installation, exact story, session, binding and generation. Qualify the executable with scoped fixture ports and explicit denial and local compatibility tests.

Depends on #242. Blocks #513. Parent #490. Estimate **2.5 implementation agent-hours**, rank **25**, **P1/S**. Exact JIT, CI and source acceptance are required before implementation or delivery. [Reviewed phase prerequisite and bounds](../../004/490/plan/2026-12-10-phase-prerequisite.md)
