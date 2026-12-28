---
{
  "blocked-by": [
    272
  ],
  "blocking": [
    270
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/dependency-readback.json",
    "plan/project-entry.json"
  ],
  "id": 273,
  "issue": "https://github.com/kburson/aitm/issues/273",
  "kind": "story",
  "origin": ".aitm/stories/001/270/story.md",
  "parent": 270,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#270 C] Verify Claude admission across restart and refusal cases",
  "trips": []
}
---

# [#270 C] Verify Claude admission across restart and refusal cases

[Issue](https://github.com/kburson/aitm/issues/273)

[GitHub #273](https://github.com/kburson/aitm/issues/273) · [#270](../270/story.md)

Project 24 Rank 228.953.

Third slice of #270 under Epic #100. After independently accepted and delivered admission, verify both original owner and exact physical spans under reopen and restart. Test missing, foreign, extra, duplicated, replaced and ineligible sources, later append, recovery, permission change, scope handoff and partial failure without weakening the capture or scope rules. Preserve fail-closed behavior and ordinary diagnostics. No folded journal intent or project ACK. #204 owns the atomic intent and continues to block #119. Epic #2, C01 and production cutover are excluded.

## Disposition

**Not delivered.** The legacy writer admission restart and refusal contract was superseded by session-owned capture. Recovery after restart and explicit coverage gaps for ambiguous native evidence carry forward in [#467](https://github.com/kburson/aitm/issues/467).

GitHub records the closure as Not planned. Project 24 records the terminal state as Done.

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

