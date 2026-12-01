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

## C20 qualification

The C20 migration is implemented and qualified on draft #628 at `51455258318ea76d07be046ca6b6495061a8f764`. The matched legacy sample launched 13,135 direct Git processes and 508 Git descendants. Every replacement sample recorded zero. Combined local Core coverage rose from 16,372 to 16,388 lines and 4,477 to 4,490 branches. Both exact hosted workflows, independent Grok 4.7 source acceptance and trusted exact-base verification passed. The story remains in Dev and the PR stays draft while the suite-wide budget is open.

[Qualification and coverage report](retro/2026-12-01-c20-zero-git-qualification.md) · [Per-node timing and launch evidence](attachments/2026-12-01-c20-qualification/c20-node-timings.csv) · [Exact hosted evidence](attachments/2026-12-01-c20-qualification/c20-hosted.json) · [Source acceptance](attachments/2026-12-01-c20-qualification/c20-source-review.json) · [Trusted verifier](attachments/2026-12-01-c20-qualification/c20-verifier.json)
