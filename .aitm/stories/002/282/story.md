---
{
  "blocked-by": [],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/full-auto-otel-1-282.json",
    "plan/2026-11-13-119-qualified-sources-reacceptance-draft.md",
    "plan/2026-11-13-282-claude-otel-close.md",
    "plan/2026-11-13-282-claude-otel-findings.md",
    "plan/claude-otel-activation-control.json",
    "plan/claude-otel-actual.json",
    "plan/claude-otel-bounded-sample.json",
    "plan/claude-otel-feasibility.json",
    "plan/claude-otel-independent-r1.md",
    "plan/claude-otel-independent-r2.md",
    "plan/claude-otel-independent-receipt.json",
    "plan/claude-otel-replay-controls.json",
    "plan/claude-otel-reproduction.md",
    "plan/github-closed.json",
    "plan/project-closed.json",
    "plan/project-entry.json",
    "plan/project-refine.json"
  ],
  "id": 282,
  "issue": "https://github.com/kburson/aitm/issues/282",
  "kind": "spike",
  "origin": ".aitm/stories/001/204/story.md",
  "parent": 100,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Spike] Measure Claude subagent telemetry coverage and story impact",
  "trips": []
}
---

# [Spike] Measure Claude subagent telemetry coverage and story impact

[Issue](https://github.com/kburson/aitm/issues/282)

[GitHub #282](https://github.com/kburson/aitm/issues/282) · [Epic #100](../100/story.md)

Project 24 Rank 229.5. This evidence spike has no native blocker edges.

## Epic #100 evidence spike

Determine how often Claude Code Agent subagents affect per-story measurement and whether native OpenTelemetry can independently corroborate request membership and usage for #204. Start from the controlled macOS 2.1.318 feasibility run. It matched five unique provider requests to the native transcripts, including both child requests. The synthetic cost share is a proof of measurement feasibility. It is not an estimate of production prevalence.

- Use a small, defined sample of already approved AITM project sources and story windows. Read only metadata and counters needed for the study. Retain keyed IDs and sanitized aggregates. Record observed sessions, prompts and stories containing the affected pattern, eligible requests and verified overlap. Publish sample dates, denominators, missing data and how representative the sample is.
- Measure affected share separately for request count, token categories and estimated API cost. Keep active time and story progress coverage separate. If the affected share can only be estimated at prompt or project level, do not allocate it to stories. Report unknown when a reliable denominator is unavailable.
- In a disposable local capture, test whether Claude's native telemetry can be joined to distinct provider requests and the exact child and parent without prompt or tool text. Compare a direct turn and a foreground Agent turn. Test duplicate delivery, dropped telemetry and restart. Treat telemetry as corroboration. It does not establish original project ownership, capture permission, or a qualifying pre-request boundary on its own.
- Limit the study to two active agent-hours before disposition. Return whether the result justifies a separate qualification design and give a quantitative answer for the sampled workload. Never apply a correction multiplier to the ledger.

Evidence only. No dependency, capture, reporting, or production changes. Epic #2, C01 and production cutover are excluded.

## Initial feasibility result

Claude 2.1.318 sent five distinct API request events to a local receiver in one synthetic session. All five joined the corresponding native transcript usage by server request identity. Both child requests carried the same child agent ID and shared their parent prompt ID. The child contributed 47.2% of estimated API cost within the one Agent prompt, with the tool-free control excluded from the denominator. This sample cannot estimate project or story prevalence. No report or ownership authority was issued. [Sanitized receipt](plan/claude-otel-feasibility.json).

The separate [qualified-source release draft](plan/2026-11-13-119-qualified-sources-reacceptance-draft.md) is ready for independent re-acceptance if pursued. Existing journal tests passed for nested overlap, mixed diagnostics and keeping the prior frontier on partial input. The tested package tree matches current remote trunk `b1ff8ce027608da942ec8ac1c7bc124500c5f145`. This is baseline evidence. It does not certify the replacement blocker.

[Bounded sample and replay findings](plan/2026-11-13-282-claude-otel-findings.md). [Reproduction](plan/claude-otel-reproduction.md). Actual records only bounded coordinator progress.

[Completed evidence disposition](plan/2026-11-13-282-claude-otel-close.md) · [Project readback](plan/project-closed.json).

<details><summary>State history</summary>

```json
[
  {
    "capability": null,
    "label": "Backlog",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "backlog",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Refine",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "refine",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Done",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "done",
    "terminal": true,
    "workflow_id": "aitm-delivery"
  }
]
```
</details>

<details><summary>Estimates</summary>

```json
{}
```
</details>

<details><summary>Guard results</summary>

```json
[]
```
</details>

<details><summary>Expansions</summary>

```json
[]
```
</details>

<details><summary>Trips</summary>

```json
[]
```
</details>

<details><summary>Test receipts</summary>

```json
[]
```
</details>

