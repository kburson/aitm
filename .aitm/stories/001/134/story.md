---
{
  "blocked-by": [
    114
  ],
  "blocking": [
    129
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/full-auto-linux-develop-1-134.json",
    "attachments/timing/full-auto-linux-malformed-frame-check-134.json",
    "attachments/timing/full-auto-linux-refine-1-134-registration.json",
    "attachments/timing/full-auto-linux-refine-1-134.json",
    "attachments/timing/full-auto-linux-source-recovery-134.json",
    "plan/2026-11-11-134-linux-codex-carrier-refine.md",
    "plan/2026-11-14-134-137-linux-carrier-preflight.md",
    "plan/2026-11-15-134-linux-codex-authenticated-refine.md",
    "plan/2026-11-15-134-linux-codex-carrier-jit-r2.md",
    "plan/2026-11-15-134-linux-codex-carrier-jit.md",
    "plan/2026-11-15-134-linux-codex-refine-r2.md",
    "plan/authenticated-refine-r1-receipt.json",
    "plan/authenticated-refine-r1.md",
    "plan/authenticated-refine-r2-receipt.json",
    "plan/authenticated-refine-r2.md",
    "plan/capture-credential-retirement.json",
    "plan/carrier-independent-source-r1-receipt.json",
    "plan/carrier-independent-source-r1.md",
    "plan/carrier-independent-source-r2-receipt.json",
    "plan/carrier-independent-source-r2.md",
    "plan/carrier-independent-source-r3-receipt.json",
    "plan/carrier-independent-source-r3.md",
    "plan/carrier-local-test-current.json",
    "plan/carrier-local-test.json",
    "plan/carrier-malformed-frame-actual.json",
    "plan/carrier-malformed-frame-confirmation.json",
    "plan/carrier-malformed-frame-exact-native-replay.json",
    "plan/carrier-malformed-frame-local-test.json",
    "plan/carrier-malformed-frame-native-replay.json",
    "plan/carrier-malformed-frame-pinned-source-recheck.txt",
    "plan/carrier-malformed-frame-signed-test.json",
    "plan/carrier-native-close.json",
    "plan/carrier-recovery-exact-native-replay.json",
    "plan/carrier-recovery-local-test.json",
    "plan/carrier-recovery-measured-actual.json",
    "plan/carrier-recovery-pinned-source-recheck.txt",
    "plan/carrier-recovery-recovery-actual-board.json",
    "plan/carrier-signed-hosted-r1.json",
    "plan/carrier-signed-hosted-r2.json",
    "plan/carrier-signed-hosted-r3.json",
    "plan/carrier-source-r3-owner-authorization.json",
    "plan/carrier-verified-delivery.json",
    "plan/codex-native-arm64-evidence.json",
    "plan/develop-actual-readback.json",
    "plan/develop-board.json",
    "plan/exact-native-replay.json",
    "plan/forwarded-sanitized.json",
    "plan/independent-jit-r1-receipt.json",
    "plan/independent-jit-r1.md",
    "plan/independent-jit-r2-receipt.json",
    "plan/independent-jit-r2.md",
    "plan/measured-actual.json",
    "plan/package-provenance.json",
    "plan/project-authenticated-planning.json",
    "plan/project-carrier-malformed-frame-actual.json",
    "plan/project-carrier-review-r1.json",
    "plan/project-carrier-review-r2.json",
    "plan/project-carrier-review-r3.json",
    "plan/project-carrier-test.json",
    "plan/project-refine-current-readback.json",
    "plan/reviews/archived-review-token-counts.json",
    "plan/sanitized-fixture-audit.json",
    "plan/verified-restart-sanitized.json",
    "plan/verified-row-order.json"
  ],
  "id": 134,
  "issue": "https://github.com/kburson/aitm/issues/134",
  "kind": "story",
  "origin": ".aitm/stories/001/100/plan/multi-project-usage-monitor-implementation-plan.md",
  "parent": 100,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[M04-LC] Linux Codex CLI native carrier and adapter bridge",
  "trips": []
}
---

# [M04-LC] Linux Codex CLI native carrier and adapter bridge

[Issue](https://github.com/kburson/aitm/issues/134)

[Epic #100](https://github.com/kburson/aitm/issues/100) · [M04 #114](https://github.com/kburson/aitm/issues/114) · [M19 #129](https://github.com/kburson/aitm/issues/129)

This source leaf comes from the M04 carrier split in the accepted Epic #100 plan. It requires the delivered #114 adapter contract and is a prerequisite of #129. The #102 credential-free probe did not establish this native carrier. Keep the surface disabled until this slice has its own evidence and acceptance.

Obtain an authenticated Linux Codex CLI receipt independently of Desktop. Prove the native command receipt, its adjoining request, exact client version and format, durable cursor continuity across restart and archived replay, and failure of unqualified surface tuples. Add sanitized exact evidence and a focused adapter bridge in the supported #114 contract. Enable only proven tuples. Preserve scope authorization for M07 and the complete host/architecture acceptance case for M19.

Reopen planning if authentic Linux evidence requires changing the #114 contract. Obtain separate design, estimate, plan and JIT approval before Develop, and stay within four implementation agent-hours. Keep raw credentials, paths, transcripts and provider identifiers private.

[Reviewed split](../114/plan/jit.md#host-evidence-and-split).

## Native Linux Refine checkpoint

Project 24 shows Refine. The local Linux host works and the native Codex CLI evidence requires an authenticated sandbox. Proposed estimate is 3.25 hours, size M, conditional on the actual carrier fitting the delivered adapter contract. Independent Refine and exact JIT remain pending. [Refine packet](plan/2026-11-11-134-linux-codex-carrier-refine.md)

Partial Actual is 0.0096 hours from the assigned Codex worker’s bounded Refine progress. [Timing receipt](attachments/timing/full-auto-linux-refine-1-134.json)

## Isolated Linux preflight

The integrity-checked official arm64 candidate launched in a clean Linux sandbox. The provider device-code sign-in command is available. Authenticated native turn capture is still required before independent Refine and JIT. [Verified package and sign-in preflight](./plan/2026-11-14-134-137-linux-carrier-preflight.md).

## Authenticated Linux capture and independent Refine

Independent Refine accepted the exact qualified Codex CLI alpha tuple, command output, following native request and archive proof at 3.25 implementation hours. JIT is next. [Native evidence](plan/codex-native-arm64-evidence.json) · [Review](plan/authenticated-refine-r2.md).

## Independent JIT

Recovery passed at 3.25 implementation hours. Develop uses the potential Linux alpha carrier only. Signed target admission remains #129. [Verdict](plan/independent-jit-r2.md).

## Linux carrier Develop evidence

The committed reader replayed the captured bytes on Linux arm64, located the marked request, preserved the archive prefix and maintained a stable keyed checkpoint across cold retry. The sanitized replay is separate from private transcript custody. The scratch Codex login was retired after replay. The host-level release qualification remains with #129. [Native replay](plan/exact-native-replay.json) · [Fixture audit](plan/sanitized-fixture-audit.json) · [Actual](plan/measured-actual.json).

## Local Test

Locked testing passed on the exact candidate. The native replay confirmed the keyed receipt and replay-safe checkpoint. [Evidence](plan/carrier-local-test.json).

## Independent source

The exact local and signed hosted carrier built against trunk. Independent source returned **HOLD**. [Signed Test](plan/carrier-signed-hosted-r1.json) · [Source receipt](plan/carrier-independent-source-r1-receipt.json).

## Source recovery

The unverified post-cutoff frontier stays held across later turns. The recovery shares the existing canonical argument check and adds proof for receipt bytes, the fixed capture fence, version pins, mixed carriers and the sanitized prefix. [Pinned base](plan/carrier-recovery-pinned-source-recheck.txt) · [Exact native replay](plan/carrier-recovery-exact-native-replay.json).

## Independent source recovery

The exact local and signed hosted carrier built against trunk. Independent source recovery returned **HOLD**. [Signed Test](plan/carrier-signed-hosted-r2.json) · [Source receipt](plan/carrier-independent-source-r2-receipt.json).

## Malformed-frame confirmation

[Focused tests](plan/carrier-malformed-frame-confirmation.json) now prove an invalid committed row holds both cold and resumed reads before a later verified turn. The two ordinary source-review attempts remain recorded. Any additional paid source review needs owner authorization.

## Owner-authorized independent source

The exact local and signed hosted carrier built against trunk. Owner-authorized independent source returned **PASS**. [Signed Test](plan/carrier-signed-hosted-r3.json) · [Source receipt](plan/carrier-independent-source-r3-receipt.json).

## Close

PR #313 merged to trunk after signed hosted Test and independent source review. Native state is Closed Completed and the Project is Done. [Delivery](plan/carrier-verified-delivery.json) · [Native Close](plan/carrier-native-close.json).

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
    "label": "Plan",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "plan",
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

