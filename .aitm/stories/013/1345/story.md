---
schema: "aitm.story/v0"
id: 1345
title: "[Spike] Can a lost issuance reply cause a duplicate GitHub issue?"
kind: "spike"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1345"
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

# [Spike] Can a lost issuance reply cause a duplicate GitHub issue?

Independent research for #1249 under #1243 · P1 · S · Two-hour timebox. No implementation approval.

## Question and experiment

Does losing the issuer’s in-memory send set permit a second create through Core, or does the persisted dispatch claim already prevent it?

- Exercise the real Core dispatch-or-observe route with a counting fake GitHub service. Compare with a direct issuer call as a diagnostic control. Preserve the same reservation and durable claim while replacing all process-local objects.
- Interrupt before sending, after the fake service accepts the create but before the reply, and after observation but before publication. Withhold the first inventory result, then reveal the original issue. Include a clean issuance, a foreign marker and an unauthenticated attempt.
- Capture claim generations, provider calls, issue IDs and final identity across two restarts. Distinguish repeat requests, duplicate issues and a safe but unresolved hold.

A second create through the authorized Core path after an accepted send supports the duplicate hypothesis. A direct-call duplicate alone does not. Show whether late visibility recovers exactly one identity without a resend, or identify the precise boundary that remains uncertain.

## Evidence and stopping rule

Use unchanged trunk f4c112179 and the isolated candidate 67b44d1dd where applicable. Pin full revisions and fixture inputs. Use disposable offline copies, injected fakes and temporary probes only. No product edits, live calls, pilot retries or private data in reports.

- [x] Retain a reproducible procedure, expected versus observed results and the counterexample or negative control.
- [x] Report supported, refuted or inconclusive, with limitations and the smallest next decision, including leaving the code unchanged. Stop at the timebox and report missing evidence. Any fix requires a separate decision.

[Original observations](https://github.com/kburson/aitm/blob/6c6b1517a/.aitm/stories/012/1249/retro/renewal.md)

Research complete. [Findings](retro/findings.md) · [Shared review and Agent Cost](../1346/retro/execution.md). No product change.
