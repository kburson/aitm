---
schema: "aitm.story/v0"
id: 1344
title: "[Spike] Can Core recover a completed GitHub projection after restart?"
kind: "spike"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1344"
parent: null
children: []
blocking: []
created: "2026-12-19T15:17:41Z"
updated: "2026-12-19T15:48:20Z"
estimate: {"hours": 2, "basis": "clock", "size": "S"}
priority: "P1"
origin: ".aitm/stories/012/1249/retro/renewal.md"
files: {"events": "events.jsonl", "plan": []}
expansions: []
trips: []
blocked-by: []
last-branch: "planning"
---

# [Spike] Can Core recover a completed GitHub projection after restart?

Independent research for #1249 under #1243 · P1 · S · Two-hour timebox. No implementation approval.

## Question and experiment

Does a pending graduation entry mean work remains, or does another durable record already prove completion? Rejection of a local-format receipt for GitHub only establishes that the formats differ.

- Trace the actual graduation, GitHub projector and restart reader for one synthetic parent and child. Identify the authoritative pending-work query and every source it reads. If no route exists, document the first missing connection.
- Compare no send, successful projection, lost reply after the board changed, and process exit before recording success. Restart twice on the same durable state with a fresh client. Include a local completion control and a mismatched project or operation.
- Record pending IDs, observed board state, receipt paths and send counts at each boundary. Distinguish an immutable historical entry from a retryable action.

The hypothesis of missing durable acknowledgement is refuted if correct completion survives restart with no resend while incomplete or mismatched work stays unresolved. Otherwise identify the first lost fact or missing capability. A board digest alone cannot establish queue state.

## Evidence and stopping rule

Use unchanged trunk f4c112179 and the isolated candidate 67b44d1dd where applicable. Pin full revisions and fixture inputs. Use disposable offline copies, injected fakes and temporary probes only. No product edits, live calls, pilot retries or private data in reports.

- [x] Retain a reproducible procedure, expected versus observed results and the counterexample or negative control.
- [x] Report supported, refuted or inconclusive, with limitations and the smallest next decision, including leaving the code unchanged. Stop at the timebox and report missing evidence. Any fix requires a separate decision.

[Original observations](https://github.com/kburson/aitm/blob/6c6b1517a/.aitm/stories/012/1249/retro/renewal.md)

Research complete. [Findings](retro/findings.md) · [Shared review and Agent Cost](../1346/retro/execution.md). No product change.
