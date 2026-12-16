---
schema: "aitm.story/v0"
id: 1213
title: "Keep ordinary story CI on Linux and defer native qualification to independent sweeps"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1213"
parent: null
children: []
blocking: []
blocked-by: []
created: "2026-12-16T14:46:05Z"
updated: "2026-12-16T15:11:13.962624Z"
last-branch: "planning"
priority: "P1"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
---

# Linux story CI and independent platform validation

[Issue 1213](https://github.com/kburson/aitm/issues/1213)

As a story owner I want ordinary PR and landed story CI to finish on Linux without waiting for hosted macOS or Windows capacity. PR #1212 required three inventory attempts.

- Preserve the required Integration cap and #1045 coverage floor check, exact 8% ceiling and per-file thresholds. Verify the full cross-platform union independently.
- Run native inventory and installed wheel comparisons on scheduled trunk and manual validation. Retain full release evidence and separate confirmed failures from queue delays.
- Coordinate with draft #1169 and guard against native dependencies returning to story jobs.
- Verify candidate CI, reviews and landed behavior. Record deferred native evidence.

Build on #1169 d9ac26c58 with the short PR CLI profile. Retain installed native tests for full sweeps and releases. Require Linux collection, charge Darwin-only catalog integration cases and withhold unverified unit credit. Independently reconcile both actual inventories on trunk. Linux and Darwin receipts for PR #1212 differed only by two Darwin-only unit nodes and 13 Linux-only nodes.

**Done** · [Linked PR #1214](https://github.com/kburson/aitm/pull/1214) · [Evidence and Agent Cost](retro/2026-12-16-delivery.md)
