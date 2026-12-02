---
schema: "aitm.story/v0"
id: 627
title: "[Core] Optimize Python-to-Git contract tests and CI shard balance"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/627"
children: []
blocking: []
blocked-by: []
created: "2026-11-30T15:32:13Z"
updated: "2026-12-02T13:16:06.960Z"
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

## C21 qualification

Both C21 workflows were migrated and qualified on draft #628 at `84b00f96015e70962ff1aea02c956e8808034cf5`. The matched legacy run used 13,618 direct Git starts and 440 Git descendants. All three five-node workflow samples and the six stubbed adapter cases recorded zero launches. Combined Core line coverage changed from 16,388 to 16,386 and branch coverage changed from 4,490 to 4,492. The report identifies the exact gain in local intent handling and the loss in the missing-transport observation path. Exact hosted repository and Core CI, independent source acceptance, and the trusted exact-base verifier passed. The story remains in Dev and the PR stays draft pending the suite-wide budget.

[Accepted C21 plan](plan/2026-12-01-c21-adapter-only.md) · [Qualification report](retro/2026-12-01-c21-zero-git-qualification.md) · [Timing and launch evidence](attachments/2026-12-01-c21-qualification/c21-node-timings.csv) · [Exact source acceptance](attachments/2026-12-01-c21-qualification/c21-source-review.json) · [Trusted verifier](attachments/2026-12-01-c21-qualification/c21-verifier.json)

## C35 qualification

The captured verification workflow stays in Core integration. On draft head `496a83c458062a1f91381a540d39c6d0737ed643`, seeded Git authority replaced 11,056 direct and 382 descendant Git starts. The three replacement timings ran with coverage off and the legacy 188.29-second pytest wall time fell to a 2.23-second median. The real locked provisioning, captured-export lane, sealed Python child, logs and retained receipts remain covered. The fresh locked Core unit runs covered identical positions before and after, with 12,359 of 18,178 lines and 3,112 of 5,888 branches. Both hosted workflows, independent source acceptance and the trusted exact-base verifier passed. The 100-start suite-wide ceiling remains open.

The local comparison uses unit coverage only. For follow-up after #627, preserve unit-only coverage distribution as a measurement constraint. The owner approved keeping existing hosted coverage behavior for #627.

[Accepted C35 plan](plan/2026-12-01-627-c35-plan.md) · [C35 qualification](retro/2026-12-01-627-c35-zero-git-qualification.md) · [Per-node measurements](attachments/2026-12-01-627-c35-qualification/c35-node-timings.csv) · [Hosted evidence](attachments/2026-12-01-627-c35-qualification/c35-hosted.json) · [Trusted verifier](attachments/2026-12-01-627-c35-qualification/c35-verifier.json)

## Delivery

[PR #628](https://github.com/kburson/aitm/pull/628) merged to trunk at `1c796c8609dcb419620d2c279b07bce743cb026a`. The landed tree matches the reviewed tree and exact trunk CI passed. [Release readiness](retro/2026-12-02-627-readiness.md) · [Delivery sign-off](retro/2026-12-02-627-delivery-signoff.md)

## Agent Cost

| Agent or evidence scope | Observed engagement | Cached input tokens | New input tokens | Output tokens | Codex API estimate | Grok reported USD |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Codex delivery | Unknown | Unknown | Unknown | Unknown | Unknown | — |
| Grok 4.7 reviews with retained provider receipts (97) | Unknown | 849,408 | 899,863 | 817,810 | — | $3.002236 |

**Actual coverage is Partial.** The Grok row covers retained unique invocations in this delivery chat. New input excludes provider-reported cache hits. Output includes provider-reported reasoning. Provider and CI wait intervals are recorded separately from engagement. Verified billed story cost is unknown.

[Partial agent cost evidence](attachments/2026-12-02-627-delivery/story-627-agent-cost.json)

GitHub closed #627 as completed. Project 24 read back Done, linked PR #628, and Partial actual coverage. [Native closeout](attachments/2026-12-02-627-delivery/native-closeout.json)
