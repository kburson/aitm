---
{
  "blocked-by": [],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/effort/session/80d250ac102e6be28bfbbd690e5a59c54ace37980365813ace788741746bb75a-r1.json",
    "attachments/effort/session/fa2d9546a52f8932165bcf5231de1f81f800bba445d3964bbc0cc02dbe7e97e7-r1.json",
    "attachments/linux-claude-qualification.md",
    "plan/project-entry.json"
  ],
  "id": 466,
  "issue": "https://github.com/kburson/aitm/issues/466",
  "kind": "story",
  "origin": ".aitm/stories/001/135/story.md",
  "parent": null,
  "schema": "aitm.story/v1",
  "state": "backlog",
  "title": "Qualify live session-owned Claude Code accounting on Linux",
  "trips": []
}
---

# Qualify live session-owned Claude Code accounting on Linux

[Issue](https://github.com/kburson/aitm/issues/466)

## Outcome

Qualify the shipped session-owned accounting path for explicitly supervised ordinary Claude Code CLI turns on one supported Linux host. Carry forward the live Linux proof from #135. The portable package already passes Linux fixtures, and live Claude capture and recovery have been demonstrated on macOS.

## Acceptance

- Use the installed effort package and existing session-owned workflow on an authenticated, isolated Linux host. Record the exact Linux distro and architecture, Claude Code version, package revision, and exercised route.
- Capture a fresh ordinary turn and a resumed turn using native evidence. Verify the exact token counters and story attribution assigned at dispatch. Recover a completed turn in a fresh process after switching the active story and verify it keeps its original attribution.
- Publish sanitized receipts through the existing planning workflow. Verify remote readback and that identical replay adds no usage or duplicate receipts. Keep missing evidence explicit and raw provider data private.
- Record independently reviewed native evidence and update the supported-route matrix only for the Linux tuple actually proved. Keep test fixtures and live qualification distinct.

Scope is bounded to the supervised CLI route. Global monitoring, legacy monitor bridge and journal changes, folded Agent accounting, and production activation are outside this story.

[#445 release qualification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/004/445/attachments/qualification-matrix.md) · [#457 delivery evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/004/457/attachments/qualification/457-delivery-report.md) · [Retired epic #301](https://github.com/kburson/aitm/issues/301)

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

