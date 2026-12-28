---
{
  "blocked-by": [
    279,
    289
  ],
  "blocking": [
    294
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/133-native-progress-20261116-291.json",
    "plan/2026-11-15-291-trunk-hold-rehearsal-plan.md",
    "plan/2026-11-15-291-trunk-hold-rehearsal-results.md",
    "plan/closure-receipt.json",
    "plan/delivery.json",
    "plan/effective-after-release.json",
    "plan/effective-after-repair.json",
    "plan/effective-before-repair.json",
    "plan/fixture/fixture.yml",
    "plan/fixture/hold-probe.yml",
    "plan/hold-released.json",
    "plan/hold-review.md",
    "plan/hold-rule.json",
    "plan/normal-rules.json",
    "plan/ordinary-after-release.json",
    "plan/recovery-replay.json",
    "plan/repair-nomination.json",
    "plan/repair-review.md",
    "plan/rule-suite-5130601719.json",
    "plan/rule-suite-5130601933.json",
    "plan/rule-suite-5130624236.json",
    "plan/rule-suite-5130629667.json",
    "plan/rule-suite-5130629935.json",
    "plan/target.json",
    "plan/verified-repair.json"
  ],
  "id": 291,
  "issue": "https://github.com/kburson/aitm/issues/291",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/2026-11-14-133-behavior-driven-validation-plan.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133] Rehearse a human-operated trunk merge hold",
  "trips": []
}
---

# [#133] Rehearse a human-operated trunk merge hold

[Issue](https://github.com/kburson/aitm/issues/291)

Parent #133. Rank 120.

Rehearse the human-operated trunk-only hold on a disposable target. Verify ordinary agents cannot merge or push to the held target, other refs remain writable, only the designated separate human can approve one repair through the normal review path, and stale green cannot lift the hold. Keep live rules unchanged.

[Reviewed epic plan](../../001/133/plan/2026-11-14-133-behavior-driven-validation-plan.md). #103 governs production.

## Rehearsal plan

[Disposable GitHub rehearsal](plan/2026-11-15-291-trunk-hold-rehearsal-plan.md) records the target, independent actor controls and exact repair requirements.

## Reviewed disposable hold rehearsal

[Provider observations](plan/2026-11-15-291-trunk-hold-rehearsal-results.md) · [Signed independent review](plan/hold-review.md) · [Shadow recovery](plan/recovery-replay.json).

The scoped agent credential could update an unheld ref while GitHub refused trunk updates, merges and hold edits. The separately identified operator role used a simulated authorization to merge one exact passing repair and acknowledged fresh recovery. The rehearsal used synthetic data. Production credential separation and cutover remain for #294.

## Closure

[Verified closure receipt](plan/closure-receipt.json).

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

