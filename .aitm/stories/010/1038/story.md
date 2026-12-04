---
schema: "aitm.story/v0"
id: 1038
title: "[Spike] Compare final-turn recovery and closeout paths for Codex Desktop"
kind: "spike"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1038"
parent: 468
children: []
blocking: []
blocked-by: []
created: "2026-12-04T20:07:06Z"
updated: "2026-12-04T20:14:07Z"
last-branch: "planning"
estimate: {"agent-hours": null, "size": null}
priority: null
origin: ".aitm/stories/004/468/design/2026-12-04-desktop-effort-closeout.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": ["attachments/2026-12-04-recovery-findings.md", "attachments/final-turn-probe.py", "attachments/final-turn-probe-results.json"]}
expansions: []
trips: []
---

# Compare final-turn recovery and closeout paths for Codex Desktop

Research child of [#468](https://github.com/kburson/aitm/issues/468). Compare a single terminal callback, exact next-boundary replay, and a bounded retry after terminal flush.

[Findings and reproduction](attachments/2026-12-04-recovery-findings.md). The spike recommends a bounded async Stop candidate with durable same-chat catch-up. Current Desktop dispatch and idle final-turn publication are live qualification gates in #468.

## Closeout

GitHub marked the spike completed and Project 24 shows Done. [Linked PR #1039](https://github.com/kburson/aitm/pull/1039) landed the findings and reproduction artifacts on planning.

## Agent Cost

| Activity | Observed engagement | Cached input tokens | New input tokens | Output tokens | Cost |
| --- | --- | ---: | ---: | ---: | --- |
| Owning-chat research and verification | Unknown | Unknown | Unknown | Unknown | Unknown |
| Isolated fixture subprocesses | Timings in the findings | 0 | 0 | 0 | No model calls |
