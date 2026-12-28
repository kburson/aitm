---
{
  "blocked-by": [
    128,
    134,
    137,
    300,
    303,
    304
  ],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 129,
  "issue": "https://github.com/kburson/aitm/issues/129",
  "kind": "story",
  "origin": ".aitm/stories/001/100/plan/multi-project-usage-monitor-implementation-plan.md",
  "parent": 100,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[M19] Native Linux qualification",
  "trips": []
}
---

# [M19] Native Linux qualification

[Issue](https://github.com/kburson/aitm/issues/129)

[GitHub issue #129](https://github.com/kburson/aitm/issues/129) · [Parent #100](../100/story.md) · [Accepted plan leaf M19](../100/plan/multi-project-usage-monitor-implementation-plan.md#m19-controlled-linux-qualification-and-delivery-gate)

**Required predecessors** [M18 #128](../128/story.md).

Use the completed [Grok #101](https://github.com/kburson/aitm/issues/101) and [Linux #102](https://github.com/kburson/aitm/issues/102) reports as applicable. They are evidence inputs carried by the parent.

Use the complete [NA-1 acceptance case](https://github.com/kburson/aitm/blob/be326aa06bbf0180969ecadb8df74cf4a37a62c4/.aitm/stories/001/100/plan/multi-project-usage-monitor-implementation-plan.md#native-acceptance-case-na-1).

This Backlog record is bound to the accepted parent plan at `be326aa06bbf0180969ecadb8df74cf4a37a62c4`. Before Develop, obtain the applicable leaf design, Refine estimate, plan and JIT approval. Validate the four implementation agent-hour cap at JIT. Paths in the accepted excerpt are relative to `packages/aitm-usage`.

## Accepted plan excerpt

### M19. Controlled Linux qualification and delivery gate

**Files** Extend `S/qualification.py`, `T/test_activation_receipt.py` and `README.md` after M18.

- [ ] Add `test_linux_receipt_requires_user_manager_ext4_native_receipts_and_arch` and `test_container_evidence_cannot_satisfy_linux_activation`. Reject any missing NA-1 outcome per target. Run red, implement and run green.
- [ ] Reproduce #102 credential-free checks on arm64 and x86-64. On each real supported target, verify authenticated Linux-native receipt and cursor continuity on Codex CLI, Claude Code and Grok Build CLI. On each architecture require two distinctly story-bound Grok turns through production admission across resume and a separate hookless eligible Grok turn counted once in its interval without a story. Prove user-manager startup, logout, allowed headless persistence, exact unit/process heartbeat, recursive watch overflow, crash replay, safe restore and qualified atomic operations on ext4. Run the complete NA-1 case and capture release receipts per target.
- [ ] Run the full locked suite and Ruff on the release candidate. Confirm the documented supported matrix matches actual receipts. Keep unqualified surfaces out of support claims. A production installation needs a separately authorized cutover with an explicit rollback or forward-recovery decision. Commit M19 and submit the integrated package for the project’s applicable review and delivery gates.

The verified Linux carrier prerequisites are [#134 M04-LC](../134/story.md) and [#135 M04-LA](../135/story.md), alongside M18 #128. [Reviewed split](../114/plan/jit.md#host-evidence-and-split).

[#137 M05-LG](../137/story.md) is the Linux Grok carrier prerequisite alongside M18 and the two M04 Linux leaves. [Reviewed M05 split](../115/plan/jit.md#carrier-and-ownership).

## Current qualified-cost prerequisite

[#300](https://github.com/kburson/aitm/issues/300) is the verified direct first-release prerequisite. Its scope is the source exclusion and sanitized coverage proof. All remaining downstream delivery gates apply.

## Disposition

**Not delivered.** Advertised Linux session-route qualification carries forward in #457. The integrated Linux monitor qualification is retired.

GitHub closed this issue as Not planned and Project 24 records the terminal state as Done. [Approved #455 assessment](../../004/455/attachments/100-child-assessment.md) · [Successor epic #456](https://github.com/kburson/aitm/issues/456).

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

