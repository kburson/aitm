---
schema: "aitm.story/v0"
id: 1041
title: "[Spike] Characterize the current Desktop child rollout for #468"
kind: "spike"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1041"
parent: 468
children: []
blocking: []
blocked-by: []
created: "2026-12-05T13:53:43Z"
updated: "2026-12-05T13:53:43Z"
last-branch: "planning"
estimate: {"agent-hours": null, "size": null}
priority: null
origin: ".aitm/stories/004/468/attachments/2026-12-05-idle-forwarded-publication.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": ["attachments/2026-12-05-current-child-format.md"]}
expansions: []
trips: []
---

# [Spike] Characterize the current Desktop child rollout for #468

[GitHub #1041](https://github.com/kburson/aitm/issues/1041)

## Outcome

Determine the exact current Codex Desktop child rollout format and what the shipped #468-adjacent adapter needs to verify owner and child attribution.

## Acceptance

- Capture a genuine supervised Desktop child and exact owner dispatch. Compare the current child header with the parent's retained header and the supported adapter tuple.
- Identify native child start, parent and root correlation, terminal marker, counters, and any copied ancestor records. Reconcile native counters exactly.
- Run the shipped adapter against the exact scoped sources and record where it accepts or holds. Verify which wrong or ambiguous candidate shapes must remain pending.
- Record sanitized evidence and a derived fixture only when necessary to explain schema behavior. Keep native source logs and identifiers private.

Research child of #468. This spike records evidence before adapter implementation or rollout allowlist changes.

## Evidence

[Research findings](attachments/2026-12-05-current-child-format.md).
