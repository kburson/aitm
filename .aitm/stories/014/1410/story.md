---
schema: "aitm.story/v0"
id: 1410
title: "[Spike] Can #1401 separate writer, CI and reviewer without installing a GitHub App?"
kind: "spike"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1410"
parent: null
children: []
blocking: []
created: "2026-12-22T17:59:25Z"
updated: "2026-12-22T17:59:31Z"
estimate: {"hours": 2, "basis": "clock", "size": "S"}
priority: "P1"
origin: "#1401 and #1176"
files: {"events": "events.jsonl", "plan": []}
expansions: []
trips: []
blocked-by: []
last-branch: "planning"
---

# [Spike] Can #1401 separate writer, CI and reviewer without installing a GitHub App?

Research for #1401 and #1176 · P1 · S · Two-hour ceiling

Determine whether the existing GitHub account, trusted workflows and independently controlled identities can meet #1401 without registering or installing an App. Distinguish independent review evidence from GitHub approval rights. Compare a separate human writer and reviewer, built-in Actions credentials, and independently signed external decisions. Use #1404 and #1405 as baselines.

- [ ] Map each role to its actual principal, permissions, secret custody, policy and revocation. Separate repository build infrastructure from distributed runtime. Record unmet requirements and owner decisions.
- [ ] Model a stable authorized operation and refusals for shared control, self-approval, two PRs with identical objects, changed base or head, stale CI, withdrawn approval, stop races and lost responses. Separate modeled controls from hosted proof. Keep merge disabled absent enforceable ordering.
- [ ] Specify a clean-install test without App credentials for downstream AITM, including optional GitHub use. Reject any solution that makes installing our App or a similar App mandatory. Show what remains unavailable without qualified authority.
- [ ] Report supported, refuted or inconclusive with source links, limits and the smallest safe trial or no-change option.

Read-only research and offline controls. No new App, accounts, credentials, invitations, test resources, settings changes, live writes through the product or cutover. No expansion of the bootstrap exception.
