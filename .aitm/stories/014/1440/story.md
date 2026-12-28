---
{
  "blocked-by": [],
  "blocking": [
    1441
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/1440-cleanup-20261224-1440.json",
    "design/paths.md",
    "plan/cleanup.md",
    "plan/delivery-checklist.md",
    "plan/path-evidence.md",
    "plan/reviews/cleanup.md",
    "retro/close.md",
    "retro/cost.md"
  ],
  "id": 1440,
  "issue": "https://github.com/kburson/aitm/issues/1440",
  "kind": "story",
  "origin": ".aitm/stories/014/1440/events.jsonl#L1",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Cleanup 1/3] Document AITM execution paths and authority boundaries",
  "trips": []
}
---

# [Cleanup 1/3] Document AITM execution paths and authority boundaries

[Issue](https://github.com/kburson/aitm/issues/1440)

Parent #1 · Phase 1 of 3

[Shared implementation plan and verification matrix](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1440/plan/cleanup.md)

## User story

As an operator or contributing agent, I want to identify which command or integration owns a task, its prerequisites and what its result proves before I choose code to change.

## Implementation

- [x] Limit the product diff to a section titled “Which path am I using?” after the opening paragraph of docs/learn/core-overview.md. Preserve the installation guide. First record the seven questions below against the current page and collect a source path, symbol and reproducible observation or limitation for every row in plan/path-evidence.md.
- [x] Check the CLI catalog, installed entry points, Python contracts, local walk and the #1402, #1433, #1435 and #1437 planning evidence. Identify inaccessible launchers. Keep registration, import, invocation, permission and actual side effects distinct. Validate the table against these cases.

| Reader question | Source and fact to verify |
|---|---|
| How do I deliver a local story? | cli/stories.py selects providers.local.LocalBacklog for local graduation. cli/lifecycle.py uses machine transitions and shared managed types. Local signoff requires no GitHub Project write. |
| Which recovery applies? | Trace bind through recovery_binding and recovery_proof, evidence through recovery, signoff through recovery_terminal and cli/stories.py through providers.projection_recovery. Separate import from executing a recovery branch. |
| What do local checks prove? | cli/catalog.py and cli/local_checks.py route local inspect, check and verify. Document selected profiles, possible GitHub reads, assessment limits and independent verification. |
| Why is GitHub unavailable? | cli/app.py checks activation and policy. The extension doctor reads host.current and prints a fixed hold. Distinguish missing command, unavailable policy, disabled extension and unbound host. Backlog.project_latest requires a projector and matching issuer. |
| What controls a managed PR? | cli/managed_lifecycle.py handles managed operations. Distinguish plan child pickup from observing a draft. The registered GitHub runtime factory returns None without a verified session. GitHub.perform_managed and publish return unsupported. Trace the separate scoped coordinator. |
| Can housekeeping send? | Inspect adoption.Terminal.require, require_pilot and the guarded send. Separate observation from operator authorization. The pilot guard blocks kburson/aitm, Project 24 and non-isolated targets. A separately authorized isolated pilot still needs the remaining checks. |
| What did offline qualification establish? | #1437 delivered a synthetic parent and child with injected services. Document cold preparation limits and the absence of live adoption credit. |

- [x] Follow session construction in provision, retire and local_ready through authenticated, matches, authorized_session and Runtime.resolve where applicable. Record trusted assertions and gaps. Verify no-session selection returns None, both unbound factories refuse with host-unbound, adoption remains unloaded and direct doctor reports Host unbound plus “governed writes disabled (#1176)”.
- [x] Retain the previously reviewed Phase 1 source controls. Use a clean pinned GitHub package tree and an absolute isolated extension path. In a dedicated Bash process export PYTHONPATH to that directory. Require diff -qr -x __pycache__ between packages/aitm-github/src/aitm_github and the imported package to exit 0 and the resolved aitm_github.__file__ to equal that directory’s aitm_github/__init__.py. Record the path before trusting provider probes. If absent or mismatched, skip those fresh probes and tests, preserve the tree and label prior results historical. Never substitute another tree. Unset PYTHONPATH before installed checks.
- [x] In a separate fresh offline Python 3.13 environment build Core and GitHub from clean pinned working-tree sources using uv pip install --offline. Record cache-resolved versions, wheel or installed file hashes and tool versions. This probe does not enforce uv.lock. Missing newer versions are harmless if installation succeeds. Omit any installed-success claim on failure. In a disposable Git repo with a trunk seed and no remote, use the test_c11 disposable review policy and default workflow. Require fresh unbound processes. Check doctor before activation (exit 2), local init (pending, 4), commit the exact bootstrap files, repeat init (0 with init_provider pending at baseline), doctor while disabled (5), then separately commit enabled = ["github"] under [extensions] in .aitm.toml. Require doctor exit 0, Host unbound, live qualification unknown, the retained-receipts reminder and the #1176 hold. Resolve discrepancies before publishing claims.
- [x] Link the local walkthrough, provider README, private-build, housekeeping and Project 24 guides. Link the pinned #1437 record only after confirming the planning blob and remote-tracking containment, otherwise cite it in text. Identify Usage as collection, Viewer as a reader and legacy-sdlc as historical. Render the table and verify links and the scoped diff. Remove only the new section on rollback.

## Acceptance criteria

- [x] An independent reader answers all seven questions from the guide and can trace each answer to plan/path-evidence.md. No unsupported installed, production, duplication or retirement claims.
- [x] The only product change is the reviewed overview insertion. Record git diff --check, link checks, baseline and candidate evidence, required CI and the merged revision before handoff.

## Delivery

Linked PR — [#1443](https://github.com/kburson/aitm/pull/1443) · [Signoff and evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1440/retro/close.md)

## Agent Cost

Partial — 270633 ms executor through 2026-12-24T16:38:29.000Z. Excludes long waits and reviewers. No training. [Timing receipt](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1440/attachments/timing/1440-cleanup-20261224-1440.json)

| Turn or sample | Engagement or duration ms | Cached input tokens | New input tokens | Output tokens | Provider USD | Billed USD |
|---|---:|---:|---:|---:|---:|---:|
| Codex executor window | 270633 | 6305821 | 23449 | 8675 | Unknown | Unknown |
| Claude Opus 5.5 High design1 | 31300 | 2527 | 9869 | 3134 | 0.14212940 | Unknown |
| Claude Opus 5.5 High xpr1 | 30137 | 2527 | 16188 | 3009 | 0.19018140 | Unknown |
| Claude Opus 5.5 High xpr1b | 18960 | 2527 | 17217 | 2054 | 0.17931340 | Unknown |
| Known subtotal | 351030 | 6313402 | 66723 | 16872 | 0.51162420 | Unknown |
| Independent Codex review | Unknown | Unknown | Unknown | Unknown | Unknown | Unknown |

Single executor turn sampled from 2026-12-24T16:22:32.000Z to cutoff using native usage records. Partial allocation by timestamp. Excludes tool waits longer than five seconds from engagement, earlier coordination, later reconciliation and unrelated work windows. Review durations are separate from Actual. New input includes cache creation. Claude amounts are CLI reports only. No complete cost series or verified bill. Leave Project Cost blank.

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

