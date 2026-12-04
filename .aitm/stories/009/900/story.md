---
schema: "aitm.story/v0"
id: 900
title: "[External adapters C05 follow-up] Route fast shadow pytest through the selected runtime"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/900"
parent: 695
children: []
blocking: [695]
blocked-by: []
created: "2026-12-04T06:54:40Z"
updated: "2026-12-04T06:54:40Z"
estimate: {"agent-hours": 2.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route fast shadow pytest through the selected runtime

Move shadow collection and execution to PytestRuntime. Preserve the
executable, configuration, observer, isolated fixtures, long traceback,
merged output, selected tests and failure behavior. Keep process-policy
assertions fake-backed and retire the matching legacy process row.
