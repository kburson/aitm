# Deferred platform validation implementation plan

**Goal** — Make routine macOS and Windows validation traceable from story closure through sweep reconciliation and any resulting delivery hold.

**Architecture** — Store durable request and observation records with story evidence on planning. Reuse repository-bound GitHub Actions reads for exact attempt and test-report custody. Expose registration, reconciliation, queue status and admission to the existing manual delivery checklist.

**Spec** — [Story acceptance](../story.md) and [approved deferred validation policy](../../../006/694/plan/deferred-platform-validation.md).

## Delivery and evidence

1. Register by story before closure. Use the immutable request ID and retain PR, story, landed trunk commit, selector IDs, scheduled slot or queue key, UTC registration time and triage owner. A retry with identical registration preserves the original; a conflicting retry fails. Publish the receipt with the story and link it from the PR and issue. A missing native run is pending queue work.
2. Reconcile an explicit recorded sweep run and attempt via authenticated read-only GitHub routes. Bind repository, workflow, trunk branch and source, then verify that the request SHA is an ancestor of the tested trunk SHA. Verify concrete job and check coverage. Store observations separately from the immutable request, retaining duplicate-safe evidence and the exact tested SHA. Treat skipped and missing selectors as incomplete.
3. Report stale requests, infrastructure failures and confirmed test failures separately. A hold cites exact failing tests, run and attempt, tested SHA, affected stories and repair owner. Repair and revalidation may proceed during the hold. Clear only with verified passes of the affected checks on trunk containing the explicitly named repair. Reopen a completed story only after causal attribution. Keep category advisory #418 and exact platform qualification on their existing routes.
4. Use Linux fixtures for idempotence, ancestry and selector mismatches, incomplete or infrastructure attempts, verified failures, admission and repair. Use the existing isolated native workflow for live evidence. Perform independent exact-source review, trusted verification and exact landed Linux CI before closure.

## First reconciliation case

Use [#878's original deferred receipt](../../878/retro/deferred-native-validation.md)
and the provider reads for [run 47279600684, attempt 1](https://github.com/kburson/aitm/actions/runs/47279600684/attempts/1).
The authenticated workflow ran on trunk at `4ecdc3de89e6bd3513c6f03508ea1abcca3490e3`,
which descends from the receipt's `8c8dd31e391f073407c46b5ba540c91cdadc90f3`.
It ran the C04 diagnostics. The routine macOS filesystem job and the routine
Windows canonical-bytes and NTFS steps were skipped. The batch remains
incomplete. Bind future evidence to the original request and retain this first
observation. Use the next eligible isolated sweep for the outstanding checks.
