---
schema: "aitm.story/v0"
id: 1410
title: "[Spike] Can #1401 separate writer, CI and reviewer without installing a GitHub App?"
kind: "spike"
state: "refine"
issue: "https://github.com/kburson/aitm/issues/1410"
parent: null
children: []
blocking: []
created: "2026-12-22T17:59:25Z"
updated: "2026-12-22T18:30:57Z"
estimate: {"hours": 2, "basis": "clock", "size": "S"}
priority: "P1"
origin: "#1401 and #1176"
files: {"events": "events.jsonl", "plan": ["plan/findings.md", "plan/controls.md"]}
expansions: []
trips: []
blocked-by: []
last-branch: "planning"
---

# [Spike] Can #1401 separate writer, CI and reviewer without installing a GitHub App?

Research for #1401 and #1176 · P1 · S · Two-hour ceiling

Determine whether the existing GitHub account, trusted workflows and independently controlled identities can meet #1401 without registering or installing an App. Distinguish independent review evidence from GitHub approval rights. Test one user account for implementation, one reusable machine account for review and trusted Actions for CI. Independence is enforced per agent. Provider diversity is optional and supplies no authorization. Use #1404 and #1405 as baselines.

- [x] Parameterize the offline cases for any single provider or mix of providers and agent runtimes. Examples include Claude (Anthropic), Grok (xAI), Codex (OpenAI), Antigravity (Google) and agents from other current or future AI labs. Vary the orchestrator, implementer and reviewer assignments independently. Include an unfamiliar provider name to detect hard-coded permissions or allowlists. Hold agent roles, capabilities and evidence constant when comparing authorization results. The orchestrator may review only if it did not implement the candidate. Require identical authorization outcomes across providers.
- [x] For each governed PR, require an explicit approving review by the designated bot for the current candidate. Reject comments, stale approvals and approvals from another identity. Distinguish GitHub enforcement from checks performed by the trusted merge process.
- [x] Demonstrate that an implementation agent and code it executes cannot read bot secrets, switch into the bot account, invoke its approval capability or use owner privileges to bypass review. Include shared credential storage and an implementation agent requesting the reviewer role as negative controls. Verify the reviewer can reject a PR and that implementation agents cannot override that decision.
- [x] Map each role to its actual principal, permissions, secret custody, policy and revocation. Separate repository build infrastructure from distributed runtime. Record unmet requirements and owner decisions.
- [x] Model a stable authorized operation and refusals for shared control, self-approval, two PRs with identical objects, changed base or head, stale CI, withdrawn approval, stop races and lost responses. Separate modeled controls from hosted proof. Keep merge disabled absent enforceable ordering.
- [x] Specify a clean-install test without App credentials for downstream AITM, including optional GitHub use. Reject any solution that makes installing our App or a similar App mandatory. Show what remains unavailable without qualified authority.
- [x] Report supported, refuted or inconclusive with source links, limits and the smallest safe trial or no-change option.

Read-only research and offline controls. No new App, accounts, credentials, invitations, test resources, settings changes, live writes through the product or cutover. No expansion of the bootstrap exception.

Delivery status · Refine · [Research and recommendation](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1410/plan/findings.md) · [Reproducible controls](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1410/plan/controls.md). Shared credentials failed. Isolated machine review merits a controlled trial. Hosted independence and landing remain unproved. Await owner decision before #1401.
