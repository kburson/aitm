---
schema: "aitm.story/v0"
id: 1465
title: "[Spike] Identify the minimum security controls for installed AITM adoption (#1458)"
kind: "spike"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1465"
parent: null
rank: null
priority: null
children: []
blocking: []
created: "2026-12-27T00:26:08Z"
estimate: {"agent-hours": null, "size": null}
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": ["attachments/SHA256SUMS", "attachments/findings.md", "attachments/reviewer-response-1.md", "attachments/reviewer-response-2.md", "attachments/run-1.json", "attachments/run-2.json"]}
expansions: []
trips: []
blocked-by: []
last-branch: "planning"
updated: "2026-12-27T00:31:29Z"
---

# [Spike] Identify the minimum security controls for installed AITM adoption (#1458)

## Decision to make

What is the least work needed for #1458 to support the original #1402 MVP under #1455? Test every control against one user-installed toolkit, an owner-selected repository and Project, the primary writer and a separately configured read-only bot. The real delivery subject is one Blocked-By preview parent and one leaf.

## Investigation phases

- [x] Trace the original acceptance criteria, later security decisions and [product architecture](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/design/product-requirements.md).
- [x] Compare the reviewed installation, CLI, GitHub provider and disconnected rehearsal. Identify what settings can supply and what still requires code.
- [x] Challenge each control against an actual failure. Distinguish necessary safeguards, optional mechanisms and changes that require an owner decision.
- [x] Record an independent Grok 4.7 High assessment and reconcile differences.
- [x] Report the smallest credible path, incremental and total active hours, assumptions and stopping conditions.

## Acceptance

Publish one recommendation with source references, alternative costs and the precise approval boundary. Cover wrong target or account, stale or concurrent updates, lost responses, independent verification and migration recovery. Account for affected reviews without counting completed work twice.

Investigation only. No implementation, new prerequisite, rank, permission changes, credentials, deployment or live pilot. Existing gates remain in force. This tracking issue is outside the real delivery pair.

## Investigation result

Use one local coordinator with the installed APIs. Keep independent signed verification and duplicate prevention. Exclude generic pilot cleanup and any new signing service. Grok revised its initial estimate after accounting for the complete integration. Its revised range is 23.1–32.5 active agent-hours. Excluding a legacy route change outside the configured path gives **22.5–31.5 active agent-hours through #1402**, including 14.1–18.8 for the connection. This exceeds the existing #1458 stop. No funding or implementation approval is implied.

[Findings and estimate](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1465/attachments/findings.md) · [Independent Grok assessment](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1465/attachments/reviewer-response-1.md) · [Reconciliation](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1465/attachments/reviewer-response-2.md)
