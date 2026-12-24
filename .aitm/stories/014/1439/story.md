---
schema: "aitm.story/v0"
id: 1439
title: "[Docs] Store the customer PowerPoint and hands-on labs in docs/tutorial"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1439"
parent: 1
rank: null
priority: null
children: []
blocking: []
blocked-by: [1438]
created: "2026-12-24T15:35:47Z"
updated: "2026-12-24T15:45:07Z"
last-branch: "planning"
estimate: {"agent-hours": null, "size": null}
origin: "https://github.com/kburson/aitm/issues/1439"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": ["attachments/AITM-Getting-Started.pptx", "attachments/AITM-Coast-Lab.zip"]}
expansions: []
trips: []
---

# [Docs] Store the customer PowerPoint and hands-on labs in docs/tutorial

## User story

As a new customer, I want an editable AITM introduction and runnable tutorial labs together on trunk so I can follow the workflow, try it locally and verify my results.

Parent #1. **Blocked by #1438** (standard CLI acceptance). Related to #1238 (Coast SDK reference) and #260 (separate Viewer release tutorial).

## Starting materials for the implementing agent

- [Download the editable PowerPoint, 27 slides with presenter notes](https://raw.githubusercontent.com/kburson/aitm/c985f5331f63745772b94caa6915412c30e9d7f7/.aitm/stories/014/1439/attachments/AITM-Getting-Started.pptx)
- [Download the Coast lab, source code, wheel, tests and README](https://raw.githubusercontent.com/kburson/aitm/c985f5331f63745772b94caa6915412c30e9d7f7/.aitm/stories/014/1439/attachments/AITM-Coast-Lab.zip)

Both files are pinned to [the planning snapshot](https://github.com/kburson/aitm/tree/c985f5331f63745772b94caa6915412c30e9d7f7/.aitm/stories/014/1439/attachments). The original lab uses `coast promote` and `coast sync` and requires a separate Core wheel. After #1438 passes, update the slides and labs to use the shared #1238 extension and verified standard AITM commands. Keep this snapshot as historical input. Build the maintained tutorial under `docs/tutorial/` on trunk.

## Acceptance criteria

- [ ] Add a tracked `docs/tutorial/README.md` on trunk and link it from the main documentation. Include the learning order, prerequisites, supported versions, setup, expected results, troubleshooting, reset and cleanup.
- [ ] Store the editable PowerPoint for “Getting started with AI Task Manager (AITM)” under `docs/tutorial/`. Start from the existing 27-slide presentation. Preserve diagrams, fictional Viewer screenshots, speaker notes, sources and exercises. Verify that the saved PowerPoint opens and renders legibly. Document how to update it.
- [ ] Store the hands-on lab guides and reproducible inputs under `docs/tutorial/labs/`. Cover exploring the Viewer demo, walking a local story through Core, and configuring and testing a customer-defined state, guard and queued action. Distinguish optional components and their availability.
- [ ] Use the existing Coast lab as source material. Reference the single maintained Coast extension from #1238 and the installed CLI acceptance scenario from #1438. Keep one implementation. Identify the original wrapper-based lab as historical if retained. Present standard-command execution as available only once verified against the documented build.
- [ ] Include the automatic and interactive approval exercises, expected refusal before approval, one request after repeated sync, successful promotion and journal verification. Explain the local SQLite reviewer’s limitations. Use synthetic data and disposable repositories.
- [ ] From a clean checkout, verify relative links, package instructions, lab commands and expected results against the documented versions. Check the slides and labs for consistency. Record how maintainers rerun these checks when Core or the SDK changes.
- [ ] Review assets for public-repository suitability. Exclude credentials, personal paths, private links, local databases and unapproved packages. Keep source materials usable without access to the author’s private workspace.

## Scope

This story covers the tutorial materials in the repository. Changes to Core, extension execution, package releases and hosted publication have separate approval and delivery paths.
