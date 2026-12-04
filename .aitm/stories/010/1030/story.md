---
schema: "aitm.story/v0"
id: 1030
title: "[CI] Collect Linux trunk coverage and publish it to GitHub Pages"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1030"
parent: 1028
children: []
blocking: [1032]
blocked-by: [1029]
created: "2026-12-04T13:55:49Z"
updated: "2026-12-04T13:59:50Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# [CI] Collect Linux trunk coverage and publish it to GitHub Pages

Parent #1028. Collect branch-enabled coverage for Core, Usage and tooling at the same successful Linux trunk commit and deploy the complete static report to GitHub Pages. Reuse the Linux CI Usage coverage artifact. Record the scope and runner time, restrict deployment to successful upstream trunk CI, prevent stale deployment, and keep the matching downloadable artifact. Verify the first live Pages report, assets and per-file data. The second successful trunk commit and operational documentation are verified in #1032. Keep publication outside ordinary PR checks.

Estimate 4 active agent-hours. P2. Direct delivery to trunk.
