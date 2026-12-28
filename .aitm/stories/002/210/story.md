---
{
  "blocked-by": [
    209
  ],
  "blocking": [
    119,
    204,
    295,
    298,
    300,
    303
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/completion-review-actual-readback-input.json",
    "attachments/timing/full-auto-completion-review-1-210.json",
    "attachments/timing/full-auto-live-desktop-1-210.json",
    "attachments/timing/full-auto-live-desktop-1-registration.json",
    "attachments/timing/full-auto-native-closure-1-210.json",
    "attachments/timing/full-auto-qualification-1-210.json",
    "attachments/timing/full-auto-qualification-1-registration.json",
    "attachments/timing/full-auto-quota-recovery-1-210.json",
    "attachments/timing/full-auto-quota-recovery-1-registration.json",
    "attachments/timing/full-auto-receipt-placement-1-210.json",
    "attachments/timing/full-auto-refine-1-210.json",
    "attachments/timing/full-auto-settlement-1-210.json",
    "attachments/timing/full-auto-settlement-close-1-210.json",
    "attachments/timing/full-auto-settlement-review-1-210.json",
    "attachments/timing/full-auto-settlement-test-1-210.json",
    "attachments/timing/live-desktop-cumulative-actual.json",
    "attachments/timing/native-closure-actual-readback-input.json",
    "attachments/timing/native-completion-qualification-actual-input.json",
    "attachments/timing/native-quota-recovery-actual.json",
    "attachments/timing/paired-settlement-actual.json",
    "attachments/timing/paired-settlement-close-actual.json",
    "attachments/timing/paired-settlement-review-actual.json",
    "attachments/timing/paired-settlement-test-actual.json",
    "attachments/timing/receipt-placement-actual-readback-input.json",
    "attachments/timing/refine-actual-readback-input.json",
    "plan/2026-11-11-210-completion-receipt-followup.md",
    "plan/2026-11-11-210-completion-receipt-proposal-review.md",
    "plan/2026-11-11-210-completion-receipt-proposal.md",
    "plan/2026-11-11-210-native-completion-qualification-jit-held-r1.md",
    "plan/2026-11-11-210-native-completion-qualification-jit-review-r1.md",
    "plan/2026-11-11-210-native-completion-qualification-jit-review-r2.md",
    "plan/2026-11-11-210-native-completion-qualification-jit.md",
    "plan/2026-11-11-210-native-terminal-refine-review.md",
    "plan/2026-11-11-210-native-terminal-refine.md",
    "plan/2026-11-11-210-qualification-checkpoint.md",
    "plan/2026-11-12-210-native-desktop-capture.md",
    "plan/2026-11-12-210-native-quota-capture-pass.md",
    "plan/2026-11-12-210-native-quota-recovery-jit-review.md",
    "plan/2026-11-12-210-native-quota-recovery-jit.md",
    "plan/2026-11-12-210-native-quota-recovery-refine-review.md",
    "plan/2026-11-12-210-native-quota-recovery-refine.md",
    "plan/2026-11-12-210-paired-settlement-jit-initial-review.md",
    "plan/2026-11-12-210-paired-settlement-jit-review.md",
    "plan/2026-11-12-210-paired-settlement-jit.md",
    "plan/2026-11-12-210-settlement-scope-disposition.md",
    "plan/accounted-command-evidence.json",
    "plan/completion-receipt-marker-sample.json",
    "plan/completion-receipt-native-sample.json",
    "plan/hosted-initial-verifier-hold.json",
    "plan/local-settlement-verification.json",
    "plan/native-close-tail.json",
    "plan/native-closure-followup.json",
    "plan/native-desktop-capture-evidence.json",
    "plan/native-desktop-quota-capture-pass.json",
    "plan/native-fixed-prefix-chronology.json",
    "plan/native-receipt-placement.json",
    "plan/native-terminal-qualification.json",
    "plan/project-completion-review-readback.json",
    "plan/project-native-closure-readback.json",
    "plan/project-receipt-placement-readback.json",
    "plan/project-refine-current-readback.json",
    "plan/project-refine-hold-readback.json",
    "plan/project-settlement-develop.json",
    "plan/project-settlement-review.json",
    "plan/project-settlement-test.json",
    "plan/settlement-ci-control-audit.md",
    "plan/settlement-hosted-id-reconciliation.json",
    "plan/settlement-hosted-raw-replay.json",
    "plan/settlement-native-close.json",
    "plan/settlement-premerge-guard.json",
    "plan/settlement-premerge-signature.json",
    "plan/settlement-source-review.md",
    "plan/settlement-verified-delivery.json",
    "plan/signed-hosted-settlement.json",
    "retro/2026-11-12-210-implementer-retrospective.md"
  ],
  "id": 210,
  "issue": "https://github.com/kburson/aitm/issues/210",
  "kind": "story",
  "origin": ".aitm/stories/001/100/plan/multi-project-usage-monitor-implementation-plan.md",
  "parent": 100,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[M08b4c] Verified paired disposition settlement",
  "trips": []
}
---

# [M08b4c] Verified paired disposition settlement

[Issue](https://github.com/kburson/aitm/issues/210)

[GitHub issue #210](https://github.com/kburson/aitm/issues/210) · [Epic #100](../100/story.md) · [Accepted split](../203/plan/2026-11-10-203-disposition-proof-split.md)

Direct child of Epic #100. Requires #209 and directly gates #119 and #204.

Qualify a genuinely settled native terminal with no later usage under chronological public-reader evidence. A proof-only EOF receipt with an unresolved boundary or absent cursor cannot settle it. Independently verify both owner and rival source/span/frontier authorities before any paired release. Derive the admitted routing ScopeView's effective hold from the one committed journal change under the existing writer and publication fence. Keep earlier evidence, first ownership, unsupported coverage, and all unresolved frontiers. M09 retains publication and project ACK.

Project 24 Rank 228.2. Size and Estimate follow independent Refine and JIT. Start Date follows Develop.

## Independent Refine checkpoint

[Refine](plan/2026-11-11-210-native-terminal-refine.md) held because no chronological public-reader control qualified a genuinely settled no-later-usage terminal. [Independent verdict](plan/2026-11-11-210-native-terminal-refine-review.md) · [Native qualification evidence](plan/native-terminal-qualification.json).

## Active Refine and qualification JIT

Project 24 shows Refine at Rank 228.2. The independent Claude review passed the amended read-only qualification JIT. The owner already authorized continuation. The synthetic qualification reader can recognize the completion while preserving existing reader outputs. A genuine Desktop disposition and later-usage control remain required for effective settlement. The installed launcher predates the monitor subcommand. The partial Actual derived from bounded coordinator progress is 0.1853 hours. [Exact amended JIT](plan/2026-11-11-210-native-completion-qualification-jit.md) · [Independent verdict](plan/2026-11-11-210-native-completion-qualification-jit-review-r2.md) · [Actual evidence](attachments/timing/native-completion-qualification-actual-input.json)

## Genuine Desktop capture

The staged launcher queued a genuine Desktop disposition, and the public reader verified its owned request. The completion was attributed to the coordinating chat's root and the reader recorded quota coverage gaps. The later-usage control kept the hold intact. [Capture and exact refusals](plan/2026-11-12-210-native-desktop-capture.md).

## Qualified Desktop capture

The re-run passed the self-root, authenticated quota, exact accounting and fixed prefix checks, and the genuine later-usage control refused the witness. The native Refine prerequisite is met. Effective paired settlement still requires its independent JIT and verified delivery. [Native pass](plan/2026-11-12-210-native-quota-capture-pass.md).


## Paired settlement Develop

The [accepted exact JIT](plan/2026-11-12-210-paired-settlement-jit.md) and its [independent PASS](plan/2026-11-12-210-paired-settlement-jit-review.md) cover a durable two-project ownership dispute and two independently proven physical frontiers. The accepted split and the live issue define the other shapes as unsupported coverage to retain. No undisputed, GAP-only, mixed, same-project content, missing-rival or diagnostic case supplies a release or advances a held frontier. [Recorded owner direction for the completion anchor](plan/2026-11-11-210-completion-receipt-followup.md).

Project 24 reads back Dev, Rank 228.2, Estimate 4.4 hours, Size M, Start date 2026-11-12, and Actual 0.4958 hours partial. Estimate includes the roughly 0.4 hours of recorded coordinator work entering Develop and up to 4 hours planned for settlement. It is a planning forecast. Review and hosted wait are tracked separately. [Project readback](plan/project-settlement-develop.json) · [Partial Actual evidence](attachments/timing/paired-settlement-actual.json).


## Exact Test entry

[PR #266](https://github.com/kburson/aitm/pull/266) is ready for review at head `ede095d8ce46d6d1dc5138a849259cfc74e34787`, tree `6f1ae4a5707f2344bbeb4c15efdb823480866feb`, and literal trunk `22f265b6aa7c24050c2d798d7e16c1796701cf64`. All 1,216 product and CLI tests and 196 helpers passed on the locked local runtime. Raw lines covered were 11,272/12,276 product and 806/849 helpers. Both required child processes produced verified coverage, and the literal v4 reader refused a v5 store. [Exact local evidence](plan/local-settlement-verification.json) · [Native chronology](plan/native-fixed-prefix-chronology.json).

The hosted run and independent exact source review remain separate gates. Project 24 reads back Test, Estimate 4.4 hours and Actual 0.5998 hours partial. [Project readback](plan/project-settlement-test.json) · [Partial Actual evidence](attachments/timing/paired-settlement-test-actual.json).


## Signed hosted Review entry

[PR #266](https://github.com/kburson/aitm/pull/266) passed all six jobs on [hosted attempt 1](https://github.com/kburson/aitm/actions/runs/43253326460/attempts/1). The delivered verifier authenticated the signature, archive, exact merge parents, head and tree. The exact reviewed-tree input was required because the existing classifier includes test files. The [independent audit](plan/settlement-ci-control-audit.md) identified only three changed test blobs and no change to gates. [Signed readback](plan/signed-hosted-settlement.json) · [Raw replay](plan/settlement-hosted-raw-replay.json) · [Test ID reconciliation](plan/settlement-hosted-id-reconciliation.json) · [Project In review](plan/project-settlement-review.json).

Independent exact source review is active. Delivery and Close remain pending.

The independent [exact source review](plan/settlement-source-review.md) passed on its first attempt. The [scope reconciliation](plan/2026-11-12-210-settlement-scope-disposition.md) confirms the accepted positive and retained unsupported cases and links the approved completion anchor. [Partial Review Actual](attachments/timing/paired-settlement-review-actual.json) is 0.6845 hours.


## Verified delivery and Close

[PR #266](https://github.com/kburson/aitm/pull/266) delivered merge `766504a02aaeb9dda339d588172dd7d5bdbd2b3f` to literal trunk. Ordered parents and exact signed tree were verified with zero diff from the accepted candidate. [Delivery](plan/settlement-verified-delivery.json) · [Final signature](plan/settlement-premerge-signature.json) · [Implementer retrospective](retro/2026-11-12-210-implementer-retrospective.md).

The [native Close readback](plan/settlement-native-close.json) verified Closed Completed and Project Done, Rank 228.2, Size M, Start 2026-11-12, Estimate 4.4 hours and Actual 0.6914 hours partial. Both #204 prerequisites are now closed. #119 still depends on the open #204. [Partial Close Actual](attachments/timing/paired-settlement-close-actual.json).

[Independently accepted R3](https://github.com/kburson/aitm/blob/54f2a7f93668d1a5c744be8a8a654a51b073e2cc/.aitm/stories/001/119/plan/2026-11-13-119-qualified-sources-reacceptance-r3.md) also makes #210 the completed prerequisite of [#295](../../002/295/story.md).

[Independently accepted #298 carrier](../../002/298/story.md) follows this completed story.

## Qualified-cost release prerequisite

[#300](https://github.com/kburson/aitm/issues/300) uses this closed predecessor. The carried original Claude prerequisites remain linked.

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
  },
  {
    "capability": null,
    "label": "Dev",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "dev",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Review",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "review",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Done",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "done",
    "terminal": true,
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

