---
schema: "aitm.story/v0"
id: 1035
title: "[CI] Add Istanbul-style navigation and visuals to the coverage report"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1035"
children: []
blocking: []
blocked-by: []
created: "2026-12-04T14:54:55Z"
updated: "2026-12-04T14:54:55Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Add Istanbul-style navigation and visuals to the coverage report

As an AITM maintainer, I want to scan for low-coverage areas, compare line and branch coverage, and open the affected source in a few clicks. This follows #1028 and applies to the existing [AITM coverage site](https://kburson.github.io/aitm/).

## Acceptance criteria

- [x] Show separate color-coded line and branch bars on the overview, directory, and file rows. Pair each bar with its percentage and covered/total counts so it can be read without color. Distinguish zero coverage, no coverable branches or lines, and unmeasured files.
- [x] Make the Line and Branch columns sortable in both directions by numeric percentage. Expose sort state to keyboard and screen-reader users, and keep rows without a percentage distinct from 0%.
- [x] Add clickable directory rollups within Core, Usage, and Tooling. Support navigation from each component through nested directories to annotated source, with breadcrumbs back to the component. Compute rollups from summed covered and total counts across measured descendant files. Show unmeasured files separately and count each measured file once per rollup.
- [x] Preserve file search, annotated source links, the published `coverage.json` contract, and the commit and CI provenance. Use the existing Linux trunk CI and GitHub Pages publication workflow and its current trigger, permissions, and deployment safeguards.
- [x] Verify that presentation totals reconcile with the published data. Check sorting, keyboard navigation, and the directory-to-source path for each component in the generated report, then confirm the refreshed GitHub Pages report after a successful Linux trunk run.

Visual reference: Istanbul's coverage bars, sortable summary columns, and directory drill-down.

[Delivery sign-off](retro/delivery.md) and [live publication proof](retro/publication-proof.json).
