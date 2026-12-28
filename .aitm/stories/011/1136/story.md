---
{
  "blocked-by": [
    242
  ],
  "blocking": [
    513
  ],
  "children": [],
  "estimate": {
    "agent_hours": 2.5,
    "basis": "effort",
    "phase": "refine",
    "priority": "P1",
    "rationale": null,
    "size": "S",
    "source": null
  },
  "expansions": [],
  "files": [
    "attachments/timing/ep21-clock.json",
    "plan/2026-12-10-jit-acceptance.json",
    "plan/2026-12-10-jit.md",
    "plan/2026-12-10-test-admission.md",
    "plan/pr-1137-initial-core.json",
    "plan/pr-1137-initial-reviewed-verifier.json",
    "plan/pr-1137-initial-verifier.json",
    "plan/pr-1137-test-candidate.json",
    "plan/reviews/2026-12-10-jit-review.md",
    "plan/reviews/pr-1137-initial-source-acceptance.json",
    "plan/reviews/pr-1137-initial-source-acceptance.md",
    "retro/ep21-closed-readback.json",
    "retro/ep21-delivery.md",
    "retro/ep21-verified-landing.json"
  ],
  "id": 1136,
  "issue": "https://github.com/kburson/aitm/issues/1136",
  "kind": "story",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/004/490/plan/2026-12-10-phase-prerequisite.md",
  "parent": 490,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core] Supply qualified installed hosted phase ports",
  "trips": []
}
---

# [Core] Supply qualified installed hosted phase ports

[Issue](https://github.com/kburson/aitm/issues/1136)

Supply qualified port context to the existing installed lifecycle, review, verification and authored closeout handlers required by #513. Select the existing committed, enabled provider and bind the authenticated phase invocation to the active installation, exact story, session, binding and generation. Qualify the executable with scoped fixture ports and explicit denial and local compatibility tests.

Depends on #242. Blocks #513. Parent #490. Estimate **2.5 implementation agent-hours**, rank **25**, **P1/S**. Exact JIT, CI and source acceptance are required before implementation or delivery. [Reviewed phase prerequisite and bounds](../../004/490/plan/2026-12-10-phase-prerequisite.md)

## Verified delivery

Signed by the Codex delivery coordinator at `2026-12-10T10:14:56Z`. [PR #1137](https://github.com/kburson/aitm/pull/1137) landed on `codex/490-integration` at `9ec9ba3f97f928785101659cb8e9367b54954fe4`. The ordered parents and result tree match the independently accepted candidate. All 147 selected Core qualification nodes passed in authenticated CI. [Hosted Core proof](plan/pr-1137-initial-core.json) · [Independent source acceptance](plan/reviews/pr-1137-initial-source-acceptance.md) · [Reviewed verifier](plan/pr-1137-initial-reviewed-verifier.json)

The installed phase handlers now resolve scoped evidence through the committed selected runtime and forward only the ports each phase uses. Cold installed subprocesses verified unavailable and foreign scopes without writes, a genuine pending guard without changing story state, and a qualified Dev to Review transition with the retained managed execution proof.

## Actual clock time

Partial Actual of 1,392.946 measured agent-seconds (0.38692944 hours). Measured activity covers the identifiable JIT and implementation turns through the accepted source commit. The between-turn approval wait, shared coordination, independent review duration, hosted CI and the C100 fixture handoff are excluded. [Timing evidence](attachments/timing/ep21-clock.json)

## Agent Cost

| Attributed work | Cached input tokens | New input tokens | Output tokens | Provider-reported cost | Billed cost |
| --- | ---: | ---: | ---: | --- | --- |
| Codex hosted phase JIT preparation | 2,957,696 | 16,082 | 6,730 | Unknown | Unknown |
| Codex hosted phase implementation and focused verification | 9,981,312 | 145,850 | 30,296 | Unknown | Unknown |
| Grok 4.7 independent JIT | 276,992 | 80,165 | 11,733 | $0.12553616 | Unknown |
| Grok 4.7 exact source acceptance | 1,005,312 | 78,964 | 11,590 | $0.24824216 | Unknown |
| Shared integration and closeout | Unknown | Unknown | Unknown | Unknown | Unknown |

Provider totals reflect the retained review receipts. Verified billed amounts are unknown.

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
{
  "refine": {
    "agent_hours": 2.5,
    "basis": "effort",
    "phase": "refine",
    "priority": "P1",
    "rationale": null,
    "size": "S",
    "source": null
  }
}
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

