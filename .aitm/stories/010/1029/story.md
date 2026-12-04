---
schema: "aitm.story/v0"
id: 1029
title: "[CI] Render a unified browsable code coverage report"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/1029"
parent: 1028
children: []
blocking: [1030]
blocked-by: []
created: "2026-12-04T13:55:45Z"
updated: "2026-12-04T13:59:50Z"
estimate: {"agent-hours": 3.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# [CI] Render a unified browsable code coverage report

Parent #1028. Generate a browsable static HTML and JSON report for Core, Usage and tooling coverage evidence. Show independent per-file line and branch counts and percentages. Provide file search or sorting and annotate covered, missed, excluded and partial-branch source lines. Handle zero hits, no branches and missing evidence distinctly. Require recognized source roots and tracked regular files from the exact checkout. Use tests for totals, missing input, unsafe source paths and output navigation. The report works at a GitHub Pages project subpath and from the downloadable bundle.

Estimate 3 active agent-hours. P2. Direct delivery to trunk.
