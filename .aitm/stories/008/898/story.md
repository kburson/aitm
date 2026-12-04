---
schema: "aitm.story/v0"
id: 898
title: "[External adapters C05 follow-up] Route Core common-directory lookups through the selected repository"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/898"
parent: 695
children: []
blocking: [695]
blocked-by: []
created: "2026-12-04T06:44:34Z"
updated: "2026-12-04T06:44:34Z"
estimate: {"agent-hours": 3.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route Core common-directory lookups through the selected repository

Preserve exact native arguments, one invocation per caller, literal
path byte framing and the selected ref adapter's prior validation.
Keep fake workflow assertions for CLI, installer, bootstrap and
continuity paths. Retire the four matching legacy Git rows.
