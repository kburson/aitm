---
{
  "blocked-by": [
    1440
  ],
  "blocking": [
    1442
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/1441-cleanup-20261224-1441.json",
    "design/audit.md",
    "plan/audit-plan.md",
    "plan/audit/README.md",
    "plan/audit/authority-checks.txt",
    "plan/audit/authority.md",
    "plan/audit/callers.csv",
    "plan/audit/candidates.md",
    "plan/audit/dispositions.csv",
    "plan/audit/duplicates.csv",
    "plan/audit/fixture-inputs.txt",
    "plan/audit/fixture-results.txt",
    "plan/audit/imports.txt",
    "plan/audit/inventory.csv",
    "plan/audit/observations.csv",
    "plan/audit/overlap.md",
    "plan/audit/versions.txt",
    "plan/audit/wheels.txt",
    "plan/delivery-checklist.md",
    "retro/close.md",
    "retro/cost.md"
  ],
  "id": 1441,
  "issue": "https://github.com/kburson/aitm/issues/1441",
  "kind": "story",
  "origin": ".aitm/stories/014/1441/events.jsonl#L1",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Cleanup 2/3] Audit callers, authorization and duplication across AITM",
  "trips": []
}
---

# [Cleanup 2/3] Audit callers, authorization and duplication across AITM

[Issue](https://github.com/kburson/aitm/issues/1441)

Parent #1 · Phase 2 of 3 · Blocked by #1440

[Shared implementation plan and verification matrix](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1440/plan/cleanup.md)

## User story

As the maintainer, I want a reproducible inventory of consumers, contracts and duplicated behavior so I can decide which code is safe to consolidate, quarantine or retire.

## Implementation

- [x] Start from the verified Phase 1 revision. This is an evidence-only story. Store the audit procedure or reproducible scripts and sanitized outputs in this story’s plan/audit/ on planning. Keep working data outside product trees. Generate inventory.csv from git ls-files at the exact trunk pin. Account for every tracked file once, including all seven packages, tools, CI, build and packaging inputs, tests, generated or vendored files, web assets and docs. Record each exclusion and reason. Reconcile counts and paths against the source manifest with zero omissions or duplicate keys.
- [x] Build callers.csv from entry points, CLI catalog and dynamic routing, extension factories, re-exports, lazy and relative imports, importlib, string registrations, workflow/config keys, scripts, subprocess invocations, test fixtures and documented Python consumers. Use Python AST plus text and configuration searches. Inspect other languages with their native build/import configuration. Record caller, callee, symbol, edge type, source line, condition, pin and confidence. Check inbound and outbound edges, including cross-package references. Validate a known lazy route, aliased import, test-only caller, dynamic path and unknown external consumer against a hand trace. Log unresolved edges.
- [x] Trace clean installed CLI subprocesses separately from the test parent. Run the shared matrix below against the audit baseline. Record module loading, actual function entry, selected provider, outcomes and fake send counts separately in observations.csv. Compare instrumented and plain results. A stripped probe, missed process or failed command leaves an explicit gap. Never use absence from a single walk as proof. Compare public exports, built wheel contents, docs, planning launchers, historical contracts and known external integrations. Obtain maintainer confirmation where callers cannot be inspected.
- [x] In authority.md map who constructs, authenticates, mounts, matches, revokes and rechecks each session and who supplies claims, identity, policy, operation, expiry, issuer and transport. Compare provision, retire, local_ready, ordered, pickup, issuance, broker, adoption, githost, protection and projection paths. Trace nested reset, stale or wrong identity, missing grant, drift between preparation and send, replay and isolated pilot refusal with injected doubles. Expect zero unauthorized sends. For an allowed fake operation verify the expected effect count and no duplicate on retry. Escalate a contradictory result separately and freeze related cleanup.
- [x] In overlap.md compare proof obligations, inputs, outputs, side effects, ordering, persistence, failure and recovery semantics. Cover managed and story lifecycles, permit/grant shapes, local_checks and verification, all recovery families, backlog and project projections, metrics, housekeeping and legacy guidance. Classify repeated names separately from identical behavior. Include Usage, Viewer, History, TIA and Agent Cost for consumer impact without expanding into rewrites.
- [x] Produce dispositions.csv keyed to inventory path and affected symbol. Require one primary disposition per file and explicit overrides for individual candidates. Record purpose, owner, supported callers, trace IDs, contract, risk, confidence, proposed action, evidence against it, missing evidence, decision and test/rollback references. Use keep, clarify, consolidate, quarantine, retire or unresolved. Treat unknown contracts, inaccessible harnesses, public APIs without retirement and tests alone as insufficient for removal. Keep untouched assets grouped only with explicit manifest membership.
- [x] Produce candidates.md with exact proposed files and symbols, dependency order, behavior invariants, compatibility and migration needs, blast radius, separate reversible slices, verification commands and owner decisions. Give each candidate a stable ID. Prioritize low-risk proven equivalence before structural moves or deletion. Include a reasoned empty result if applicable.

## Acceptance criteria

- [x] Independent review reproduces inventory totals and sampled caller traces, challenges every proposed change and confirms coverage of the seven Phase 1 paths. Each material finding resolves to a disposition or named open question. Include the denied and allowed fake scenarios and any coverage gaps.
- [x] Record the audit revision and digests. Obtain a named contract owner’s written decision for each candidate before implementation. An approved audit can contain deferred or rejected candidates. No product edits or automatic retirement.

## Delivery

Linked PR — None. Evidence-only planning deliverable with no product changes. · [Signoff and evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1441/retro/close.md)

## Agent Cost

Partial — 1040895 ms executor through 2026-12-24T17:26:16.000Z. Excludes long waits and reviewers. No training. [Timing receipt](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1441/attachments/timing/1441-cleanup-20261224-1441.json)

| Turn or sample | Engagement or duration ms | Cached input tokens | New input tokens | Output tokens | Provider USD | Billed USD |
|---|---:|---:|---:|---:|---:|---:|
| Codex executor window | 1040895 | 13580681 | 128965 | 37866 | Unknown | Unknown |
| Claude Opus 5.5 High design2 | 27038 | 2527 | 10410 | 3000 | 0.14377740 | Unknown |
| Claude Opus 5.5 High design2b | 20959 | 2527 | 11519 | 2250 | 0.13764940 | Unknown |
| Claude Opus 5.5 High xpr2 | 56482 | 658 | 26059 | 5703 | 0.32265560 | Unknown |
| Claude Opus 5.5 High xpr2b | 25752 | 2527 | 26067 | 2398 | 0.25699340 | Unknown |
| Known subtotal | 1171126 | 13588920 | 203020 | 51217 | 0.86107580 | Unknown |
| Independent Codex review | Unknown | Unknown | Unknown | Unknown | Unknown | Unknown |

Single executor turn sampled from 2026-12-24T16:40:48.000Z to cutoff using native usage records. Partial allocation by timestamp. Excludes tool waits longer than five seconds from engagement, earlier coordination, later reconciliation and unrelated work windows. Review durations are separate from Actual. New input includes cache creation. Claude amounts are CLI reports only. No complete cost series or verified bill. Leave Project Cost blank.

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
    "label": "Ready for Plan",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "ready-for-plan",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Plan",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "plan",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Dev",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "dev",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Review",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "review",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Dev",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "dev",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Review",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "review",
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

