---
schema: "aitm.story/v0"
id: 1032
title: "[CI] Document and verify the published coverage site"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1032"
parent: 1028
children: []
blocking: []
blocked-by: [1030]
created: "2026-12-04T14:07:58Z"
updated: "2026-12-04T14:07:58Z"
estimate: {"agent-hours": 1.5, "size": "XS"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Document and verify the published coverage site

Parent #1028. Add the verified stable Pages report URL to the README and document how to interpret per-file line and branch coverage, read commit provenance, download the matching artifact, and retry a failed publication. After the initial #1030 deployment works, use this subsequent normal Linux trunk run to verify that the public report advances to a distinct commit. Verify the first and second published reports and a superseded deployment attempt.

Estimate 1.5 active agent-hours. P2. Direct delivery to trunk.
