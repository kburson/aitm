---
{
  "blocked-by": [
    115,
    119
  ],
  "blocking": [
    121,
    320,
    325,
    326
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/full-auto-wake-park-decoder-1-120.json",
    "attachments/timing/full-auto-wake-park-develop-1-120.json",
    "attachments/timing/full-auto-wake-park-refine-1-120.json",
    "attachments/timing/full-auto-wake-park-source-recovery-1-120.json",
    "plan/2026-11-15-120-wake-park-jit-r2.md",
    "plan/2026-11-15-120-wake-park-jit.md",
    "plan/2026-11-15-120-wake-park-narrowed-refine.md",
    "plan/2026-11-15-120-wake-park-refine.md",
    "plan/2026-11-15-120-wake-scheduler-installer-split-r1.md",
    "plan/2026-11-15-120-wake-scheduler-installer-split.md",
    "plan/jit-entry-proof.txt",
    "plan/jit-r2-proof.txt",
    "plan/measured-actual.json",
    "plan/planning-board.json",
    "plan/producer-test-board.json",
    "plan/refine-r3-owner.json",
    "plan/reviews/archived-review-token-counts.json",
    "plan/wake-installer-split-independent-review-r1.md",
    "plan/wake-installer-split-independent-review.md",
    "plan/wake-installer-split-native-readback.json",
    "plan/wake-installer-split-review-r1-receipt.json",
    "plan/wake-installer-split-review-receipt.json",
    "plan/wake-park-frame-decoder-local-test.json",
    "plan/wake-park-independent-jit-r1-receipt.json",
    "plan/wake-park-independent-jit-r1.md",
    "plan/wake-park-independent-jit-r2-receipt.json",
    "plan/wake-park-independent-jit-r2.md",
    "plan/wake-park-independent-refine-r1-receipt.json",
    "plan/wake-park-independent-refine-r1.md",
    "plan/wake-park-independent-refine-r2-receipt.json",
    "plan/wake-park-independent-refine-r3-receipt.json",
    "plan/wake-park-independent-refine-r3.md",
    "plan/wake-park-independent-source-r1-receipt.json",
    "plan/wake-park-independent-source-r1.md",
    "plan/wake-park-independent-source-r2-receipt.json",
    "plan/wake-park-independent-source-r2.md",
    "plan/wake-park-local-test.json",
    "plan/wake-park-native-close.json",
    "plan/wake-park-project-dev.json",
    "plan/wake-park-project-framing-actual.json",
    "plan/wake-park-project-refine-hold.json",
    "plan/wake-park-project-refine-r2.json",
    "plan/wake-park-project-refine.json",
    "plan/wake-park-project-source-r1.json",
    "plan/wake-park-project-source-r2.json",
    "plan/wake-park-project-source-recovery-test.json",
    "plan/wake-park-refine-actual.json",
    "plan/wake-park-signed-hosted-r1.json",
    "plan/wake-park-signed-hosted-r2.json",
    "plan/wake-park-source-recovery-candidate.json",
    "plan/wake-park-source-recovery-local-test.json",
    "plan/wake-park-verified-delivery.json"
  ],
  "id": 120,
  "issue": "https://github.com/kburson/aitm/issues/120",
  "kind": "story",
  "origin": ".aitm/stories/001/100/plan/multi-project-usage-monitor-implementation-plan.md",
  "parent": 100,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[M10] Wake and park scheduler",
  "trips": []
}
---

# [M10] Wake and park scheduler

[Issue](https://github.com/kburson/aitm/issues/120)

[GitHub issue #120](https://github.com/kburson/aitm/issues/120) · [Parent #100](../100/story.md) · [Accepted plan leaf M10](../100/plan/multi-project-usage-monitor-implementation-plan.md#m10-private-wake-ingress-and-parked-session-scheduling)

**Required predecessors** [M05 #115](../115/story.md), [M09 #119](../119/story.md).

This Backlog record is bound to the accepted parent plan at `be326aa06bbf0180969ecadb8df74cf4a37a62c4`. Before Develop, obtain the applicable leaf design, Refine estimate, plan and JIT approval. Validate the four implementation agent-hour cap at JIT. Paths in the accepted excerpt are relative to `packages/aitm-usage`.

## Accepted plan excerpt

### M10. Private wake ingress and parked-session scheduling

**Files** Create `S/monitor_scheduler.py` and `T/test_monitor_scheduler.py`. Add wake ingress to `S/monitor_control.py`, approved provider producers in `S/sources/hooks.py` and `monitor park --session-ref ID` and `monitor hooks install --project UUID --provider ID` in `S/cli.py`.

**Contract** `Scheduler.notify(hint: WakeHint) -> None` and `Scheduler.take_due(now: float, limit: int) -> tuple[WorkItem, ...]`. Use a same-user Unix socket inside the pinned private state directory for wake ingress. Reject a mismatched peer UID, bounded-message violations and unauthorized source locators. Resolve raw locators transiently and return a nonblocking best-effort result so a failed wake cannot stall a provider. Persist only allowlisted keyed hints. Coalesce by native provider, session and verified turn where available. Apply Active, Settling and Parked as scheduling states. Explicit park carries no workflow or scope authority. `HookSender.notify(event: HookEvent) -> WakeDisposition` publishes bounded best-effort signals. The installer verifies owner approval and the pinned provider surface. Use an owned Codex user-local plugin in its private provider home, an owned Claude Code hook entry in user-local settings, and an owned Grok Build file in the private Grok user hooks directory. Filter out unauthorized context before persistence. Preserve foreign hooks and native trust. The installed launcher resolves approved private settings itself. Embed no checkout, state or socket path in the command and change no tracked repository files. M10 tests and M15 rehearsal use isolated provider homes. Use checked ctypes for peer credentials where required. [Codex plugins](https://developers.openai.com/plugins/build/plugins) · [Claude Code settings](https://code.claude.com/docs/en/settings) · [Grok hooks](https://docs.x.ai/build/features/skills-plugins-marketplaces#hooks) The Grok scope producer uses the qualified M05 prompt-scoped carrier to carry an M07 authorized marker proposal. The adapter joins it to a durable completion. A wake sender alone has no marking authority. Keep fairness when another project is blocked.

- [ ] Write `test_park_final_catchup_then_late_write_reopens`, `test_stale_stop_cannot_park_newer_turn`, and `test_duplicate_and_missing_hooks_keep_idempotent_progress`. Verify concurrent turns, resume, retained cursors and bounded quiet backoff. A lost or refused wake must allow the provider to proceed and leave native reconciliation able to recover. Test an approved install with unchanged tracked files, consumed wake retirement and explicit park without scope change.
- [ ] Run red. Implement the scheduler using monotonic deadlines and bounded work units. Run green with `test_monitor_delivery.py`. Commit M10.

## Refine

The native Close records for #115 and #119 release M10 at Rank 240. [Wake and park refinement](plan/2026-11-15-120-wake-park-refine.md) is queued for its initial independent review.

The first independent Refine estimated six hours for the unsplit leaf and returned HOLD at its four-hour cap. The Board Estimate is provisional while the scheduler and installer split is reviewed. [Refine receipt](plan/wake-park-independent-refine-r1-receipt.json).

## Accepted scheduler-only scope

The [independently accepted split](plan/2026-11-15-120-wake-scheduler-installer-split.md) assigns the native installers to [#320](../../003/320/story.md). #120 retains its scheduler, private ingress and generic sender. [Native graph readback](plan/wake-installer-split-native-readback.json).

[The narrowed Refine](plan/2026-11-15-120-wake-park-narrowed-refine.md) carries a provisional 3.5-hour estimate and Size M. The second paid Refine reached the runner's turn limit on a tool request before returning a verdict. [Attempt receipt](plan/wake-park-independent-refine-r2-receipt.json).

The owner-authorized third Refine passed at 3.5 hours, Size M. [Refine receipt](plan/wake-park-independent-refine-r3-receipt.json) · [Exact JIT](plan/2026-11-15-120-wake-park-jit.md).

## Develop

Independent JIT recovery passed. Start the accepted four-path scheduler and ingress slice at the [exact plan](plan/2026-11-15-120-wake-park-jit-r2.md) and [JIT receipt](plan/wake-park-independent-jit-r2-receipt.json).

## Test

The scheduler and same-account wake ingress passed focused tests and native peer credential probes. The exact candidate passed 1,385 locked local tests. [Test proof](plan/wake-park-local-test.json) · [PR #322](https://github.com/kburson/aitm/pull/322).

The wake listener now refuses a malformed frame when decoding exceeds the recursion limit and continues taking valid work. The corrected exact candidate passed 1,386 locked local tests. [Corrected Test proof](plan/wake-park-frame-decoder-local-test.json).

## Independent source

The exact scheduler and private wake ingress passed signed Test. Independent source returned **HOLD**. [Signed Test](plan/wake-park-signed-hosted-r1.json) · [Source receipt](plan/wake-park-independent-source-r1-receipt.json).

## Source recovery

The recovery schedules a verified stop-only current turn, rotates streams within each project, and proves journal capacity and endpoint identity with bounded regression tests. [Recovery candidate](plan/wake-park-source-recovery-candidate.json).

## Independent source recovery

The exact scheduler and private wake ingress passed signed Test. Independent source returned **PASS**. [Signed Test](plan/wake-park-signed-hosted-r2.json) · [Source receipt](plan/wake-park-independent-source-r2-receipt.json).

## Close

PR #322 merged to trunk after signed hosted Test and independent source review. Native state is Closed Completed and the Project is Done. [Delivery](plan/wake-park-verified-delivery.json) · [Native Close](plan/wake-park-native-close.json).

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
    "label": "Refine",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "refine",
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

