---
schema: "aitm.story/v0"
id: 627
title: "[Core] Optimize Python-to-Git contract tests and CI shard balance"
kind: "story"
state: dev
issue: "https://github.com/kburson/aitm/issues/627"
children: []
blocking: []
blocked-by: []
created: "2026-11-30T15:32:13Z"
updated: "2026-11-30T15:36:24Z"
files: {"events":"events.jsonl","design":[],"plan":["plan/2026-11-30-git-contract-optimization.md"],"attachments":[]}
---

# Python-to-Git contract and Core CI optimization

[Native story](https://github.com/kburson/aitm/issues/627) · [Optimization plan](plan/2026-11-30-git-contract-optimization.md)

## Optimization measurements

[Draft PR #628](https://github.com/kburson/aitm/pull/628) · [Five-second timing report](retro/2026-11-30-627-test-optimization.md) · [Full per-test timing CSV](attachments/2026-11-30-627-per-test-timings.csv) · [Measurement summary](plan/2026-11-30-627-measurement-summary.json)

## Full draft baseline and C20 plan

The uncapped macOS run at draft head `15ae867bfe41e2df6f5d348fe639e70d962e69bc` reconciled 4,154 passing observations and two platform skips after same-tree retries. The corrected primary run recorded 148,700 direct Git starts and 6,477 Git descendants. C20 identity issuance accounted for 13,643 starts in both full samples. Its exact plan targets zero and retains five Core integration shards based on the hosted timing replay. Independent Grok 4.7 review returned PASS with zero tool calls. Story #627 remains in Dev and PR #628 remains draft.

[Full coverage and launch baseline](retro/2026-12-01-627-full-coverage-and-git-baseline.md) · [Accepted C20 plan](plan/2026-12-01-c20-adapter-only.md) · [Independent review receipt](plan/2026-12-01-c20-plan-review.json) · [Observed UTC timing](attachments/2026-12-01-627-full-baseline/engagement.json)
