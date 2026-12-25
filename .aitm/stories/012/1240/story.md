---
schema: "aitm.story/v0"
id: 1240
title: "[Viewer] Deliver interactive dependency maps in the private local viewer"
kind: "epic"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1240"
parent: 1
rank: 380
children: [1372, 1373, 1374, 1375]
blocking: [1241]
created: "2026-12-17T22:35:25Z"
updated: "2026-12-25T18:49:52Z"
estimate: {"agent-hours": 14.0, "size": "Epic", "scope": "preliminary implementation"}
priority: "P3"
origin: ".aitm/stories/002/264/plan/viewer-pickup.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1239]
last-branch: "planning"
---

# [Viewer] Deliver interactive dependency maps in the private local viewer

Owner-approved transfer of D5–D7 from #264. Parent #1 · P3 · Rank 340 · Epic · Preliminary 14 implementation agent-hours. Blocked by #1239. Independent of #258 and #1171.

[Pickup findings](https://github.com/kburson/aitm/blob/planning/.aitm/stories/002/264/plan/viewer-pickup.md) · [Accepted design](https://github.com/kburson/aitm/blob/planning/.aitm/stories/002/264/design/dependency-maps.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/002/264/plan/dependency-maps-implementation-plan.md)

## Acceptance and sequence

- [x] D5 (3.75 h). Pin the approved private Core export and verify the admission contract before UI work. Implement the TypeScript projection through the #250 adapter. Run all shared D2 fixtures, including restricted visibility, directional gaps, cycle holds, gates, reverse disagreements and shortest witnesses. Register Python and TypeScript parity in CI.
- [x] D6a (2.75 h). Implement exploration, selection, filtering and collapse. Preserve shared and focused nodes. Restore declarations when visible witnesses disappear.
- [x] D6b (3.75 h). Integrate a top-to-bottom graph, keyboard and pointer navigation, equivalent accessible text, detail and nested links into #251. Verify focus recovery, audit paths, withheld readiness and narrow layout.
- [x] D7 (3.75 h). Commit only the latest eligible refresh atomically. Clear every old surface on project or audience change. Test stale and revoked inputs, state-only changes and selection recovery. Qualify the full viewer build, tests, clean private installation, pinned replay and read-only behavior.

Use the linked plan for the full test matrix. Decompose at pickup. Record exact CI, independent review, receipts and signoff. No hosted deployment required.

Delivered by [PR #1376](https://github.com/kburson/aitm/pull/1376) at 655bf31208b8a0a49a3d322c9f0647dc35345724. [Private qualification and signoff](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1240/retro/qualification.md). Partial Actual 0.513 hours includes waits.

## Agent Cost

| Actor | Cached input | New input | Output | Reported USD | Billed USD |
| --- | ---: | ---: | ---: | ---: | ---: |
| Codex | Unknown | Unknown | Unknown | Unknown | Unknown |
| Grok 4.7 · f3bb7477f | 1,152 | 38,970 | 14,128 | 0.05551656 | Unknown |
| Grok 4.7 · cb97d8e75 | 1,280 | 40,027 | 18,934 | 0.06606132 | Unknown |

Review usage applies to the whole change. Child allocations and billed totals are unknown.
