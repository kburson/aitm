---
{
  "blocked-by": [
    457
  ],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/effort/coverage/b22bacadb82b2ce44bc20fd04ec873cfd70583db85573037ed096a06784100e6.json",
    "attachments/effort/reports/0feeb1478d08640faee709e4fff72b4e60d5cf39191eba36a9ca99baa0f0c40e.json",
    "attachments/effort/session/021bb7a2cbf10b0c5d4fcea597fb9313b7da20e0b6376f454a56adbc3b1162e6-r1.json",
    "attachments/effort/session/050aa872027a25f581359b152a473f9cecb7bb6a76a00db58e8e45ff11030030-r1.json",
    "attachments/effort/session/2033d1a0782e55bba0b7bad845bb36106ab6ad725d74e5bcbc4cda04c9119d04-r1.json",
    "attachments/effort/session/e2cea13ef9809b3842d51403b68271d1c72965a2841a6c18dafc90f6c5b81c96-r1.json",
    "attachments/effort/session/f16038236a38d5aaaa636948e9cb9467a6c61e5e6ef029c765ccd9e0dcf2c858-r1.json",
    "attachments/qualification/461-agent-cost.json",
    "attachments/qualification/461-automated-agent-cost.json",
    "attachments/qualification/461-automated-closeout-evidence.json",
    "attachments/qualification/461-automated-closeout-findings.md",
    "attachments/qualification/461-automated-independent-review.md",
    "attachments/qualification/461-closeout-findings.md",
    "attachments/qualification/461-closeout-readback.json",
    "attachments/qualification/461-closeout-usage.json",
    "attachments/qualification/461-delivery-index.json",
    "attachments/qualification/461-forwarded-capture.json",
    "attachments/qualification/461-forwarded-capture.md",
    "attachments/qualification/461-independent-delivery-review.md",
    "plan/2026-11-25-agent-owned-closeout.md",
    "plan/2026-11-25-automated-solo-and-orchestrator.md",
    "plan/2026-11-25-forwarded-route-addendum.md",
    "plan/reviews/2026-11-26-2026-11-25-agent-owned-closeout-review-6917279c6cb365288f72331515479504/review-6917279c6cb365288f72331515479504-author-response-1.md",
    "plan/reviews/2026-11-26-2026-11-25-agent-owned-closeout-review-6917279c6cb365288f72331515479504/review-6917279c6cb365288f72331515479504-review-manifest.md",
    "plan/reviews/2026-11-26-2026-11-25-agent-owned-closeout-review-6917279c6cb365288f72331515479504/review-6917279c6cb365288f72331515479504-reviewer-response-1.md",
    "plan/reviews/2026-11-26-2026-11-25-agent-owned-closeout-review-6917279c6cb365288f72331515479504/review-6917279c6cb365288f72331515479504-reviewer-response-2.md",
    "plan/reviews/2026-11-26-2026-11-25-automated-solo-and-orchestrator-review-5e4ffbe5200ec0c4dab1e749914830f7/review-5e4ffbe5200ec0c4dab1e749914830f7-author-response-1.md",
    "plan/reviews/2026-11-26-2026-11-25-automated-solo-and-orchestrator-review-5e4ffbe5200ec0c4dab1e749914830f7/review-5e4ffbe5200ec0c4dab1e749914830f7-review-manifest.md",
    "plan/reviews/2026-11-26-2026-11-25-automated-solo-and-orchestrator-review-5e4ffbe5200ec0c4dab1e749914830f7/review-5e4ffbe5200ec0c4dab1e749914830f7-reviewer-response-1.md",
    "plan/reviews/2026-11-26-2026-11-25-automated-solo-and-orchestrator-review-5e4ffbe5200ec0c4dab1e749914830f7/review-5e4ffbe5200ec0c4dab1e749914830f7-reviewer-response-2.md",
    "retro/2026-11-25-automated-delivery-sign-off.md",
    "retro/2026-11-25-delivery-sign-off.md"
  ],
  "id": 461,
  "issue": "https://github.com/kburson/aitm/issues/461",
  "kind": "spike",
  "origin": ".aitm/stories/004/457/attachments/qualification/457-desktop-forwarded-route.md",
  "parent": 456,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Spike] Validate agent-owned settlement and publication at story closeout",
  "trips": []
}
---

# [Spike] Validate agent-owned settlement and publication at story closeout

[Issue](https://github.com/kburson/aitm/issues/461)

[GitHub #461](https://github.com/kburson/aitm/issues/461)

Follow-up to #457 in Epic #456. Validate whether the chat agent can settle and publish its own and supervised turn receipts using the existing caller-owned helper and planning writer.

## Experiment

- Use a disposable Desktop chat and a bounded enrolled story. Capture the owner and one supervised subagent. Leave at least one callback pending until native retention is available. Switch the active story before settlement and reopen the store in a fresh process.
- Have the chat agent invoke the supported retry and publish commands as part of ordinary story closeout. Verify exact owner and subagent receipts land once on the original story on protected `planning`. Repeat the same batch and verify identical remote bytes with no duplicate registration.
- Exercise an unavailable or ambiguous publication result using the existing authorized writer and readback. Verify unresolved evidence stays visible and unassigned when the original binding cannot be proved.
- Record the exact operator steps, extra model turns, timing, review and cost, publication authority, and any required human intervention. Recommend the smallest viable closeout workflow. Keep collection session-owned and use existing project permissions.

[Composer and delayed recovery evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/004/457/attachments/qualification/457-desktop-forwarded-route.md)

## Refined acceptance

- Reuse the qualified disposable Desktop composer path. Enroll #461 and capture one owner and one child. Record at least one durable pending terminal callback, switch the active story, and settle exact retained evidence in fresh CLI processes.
- The same Desktop chat agent freezes and publishes the original story batch with the supported CLI. Read both receipts back from protected planning and compare canonical bytes, identity uniqueness and story assignment after repeat publication.
- Demonstrate a publication refusal through the shipped writer and a separate missing-binding control. Preserve pending evidence and show that uncertain attribution cannot enter either story's batch.
- Deliver sanitized results, independently reviewed plan and evidence, elapsed time and turn usage where observed, publication authority, human actions, and a recommendation. Keep closeout turn coverage and unknown costs visible. The spike permits an evidence-backed negative result and owns no product changes.

[Qualification plan](plan/2026-11-25-agent-owned-closeout.md)

Claude Sonnet 5.5 accepted the revised plan in the brokered XPR. The exact accepted artifact and review rounds are pinned in the [XPR manifest](plan/reviews/2026-11-26-2026-11-25-agent-owned-closeout-review-6917279c6cb365288f72331515479504/review-6917279c6cb365288f72331515479504-review-manifest.md).

The direct-forwarded capture reproduced the owner-start gap. The retained child stayed unassigned after exact retry in the separate control. [Forwarded capture checkpoint](attachments/qualification/461-forwarded-capture.md).

The disposable agent recovered and published the two exact forwarded turns through the authorized writer. GitHub independently confirmed both bytes and replay remained at the same commit. The composer qualification remains outside the observed #461 result. [Closeout findings](attachments/qualification/461-closeout-findings.md).

[Delivery review](attachments/qualification/461-independent-delivery-review.md) · [Coordinator sign-off](retro/2026-11-25-delivery-sign-off.md).

## Agent Cost

| Agent turn | Measured seconds | Cached input tokens | New input tokens | Output tokens | Cost reference USD |
| --- | ---: | ---: | ---: | ---: | ---: |
| Desktop owner capture | 8.242 | 125,568 | 912 | 86 | $0.015241 |
| Desktop supervised child | 2.943 | 42,112 | 728 | 5 | $0.005717 |
| Desktop closeout authority refusal | 16.899 | 127,872 | 5,585 | 610 | $0.030057 |
| Desktop authority readback | 26.447 | 244,864 | 6,010 | 976 | $0.046266 |
| Desktop publication turn | 51.433 | 433,408 | 4,732 | 1,800 | $0.070805 |
| Claude plan XPR round 1 | 33.759 | 289,646 | 35,345 | 4,044 | $0.210753 |
| Claude plan XPR round 2 | 15.863 | 251,553 | 8,260 | 1,930 | $0.077475 |
| Claude addendum XPR attempt, unsealed | 15.657 | 161,378 | 28,651 | 1,694 | $0.147662 |
| Claude delivery evidence review 1 | 41.344 | 658 | 12,064 | 5,291 | $0.101228 |
| Claude delivery evidence review 2 | 36.598 | 12,720 | 12,326 | 4,839 | $0.200190 |
| Claude delivery evidence review 3 | 7.453 | 25,044 | 9,899 | 1,043 | $0.252716 |
| Coordinator turn through native frame | Unknown | 18,585,472 | 338,094 | 48,236 | Unknown |
| **Measured subtotal** | **256.638** | **20,300,295** | **462,606** | **70,554** | **$1.158110** |

Recorded time sums separate observations, including overlap. Desktop and brokered review rows use native boundaries. The delivery review rows use Claude CLI elapsed. New input includes cache writes. The coordinator usage covers native request frames through 2026-11-26T00:46:07.451Z and is partial. Coordinator engagement and cost are Unknown at this cutoff. Verified billed charges are Unknown. [Usage and cost evidence](attachments/qualification/461-agent-cost.json).

## Reopened qualification

The owner asked Grok to reopen #461 and finish the accepted composer test. The forwarded experiment verified exact recovery and publication for that route. The original composer delayed-settlement criterion remains open. The previous receipt identities are retained with their fallback provenance.

## Automated qualification

Grok drafted the revised solo and orchestrator qualification at the owner’s direction. Claude accepted the exact revised plan in brokered XPR. The controller runs both routes from the owning chat. Composer input is a historical control. [Accepted automated plan](plan/2026-11-25-automated-solo-and-orchestrator.md) · [XPR manifest](plan/reviews/2026-11-26-2026-11-25-automated-solo-and-orchestrator-review-5e4ffbe5200ec0c4dab1e749914830f7/review-5e4ffbe5200ec0c4dab1e749914830f7-review-manifest.md).

The automated run published three new receipts. The recorded evidence separates the retrospective solo turn from the pre-enrolled delegated pair, and the replay kept the protected commit and all receipt bytes identical. [Automated findings](attachments/qualification/461-automated-closeout-findings.md).

[Automated evidence approval](attachments/qualification/461-automated-independent-review.md) · [Automated run sign-off](retro/2026-11-25-automated-delivery-sign-off.md).

## Agent Cost for the automated run

| Agent turn | Measured seconds | Cached input tokens | New input tokens | Output tokens | Cost reference USD |
| --- | ---: | ---: | ---: | ---: | ---: |
| Completed solo turn | 28.782 | 496,896 | 4,880 | 1,238 | $0.071830 |
| Delegated owner | 9.469 | 126,592 | 41,372 | 106 | $0.096463 |
| Native subagent | 3.244 | 55,936 | 736 | 5 | $0.007116 |
| Grok plan revision | Unknown | 1,664 | 51,020 | 15,888 | $0.134776 |
| Claude brokered XPR round 1 | 44.799 | 206,589 | 35,450 | 5,555 | $0.217985 |
| Claude brokered XPR round 2 | 21.176 | 254,502 | 9,657 | 2,829 | $0.092348 |
| Claude delivery evidence review 1 | 69.204 | 658 | 13,278 | 9,869 | $0.151864 |
| Claude delivery evidence review 2 | 14.662 | 13,934 | 18,865 | 2,010 | $0.248813 |
| Active controller, partial cutoff | Unknown | 16,249,600 | 315,718 | 37,088 | Unknown |
| **Measured subtotal** | **191.336** | **17,406,371** | **490,976** | **74,588** | **$1.021194** |

These durations sum separate observations and can overlap. The controller remains active and is measured through 2026-11-26T01:59:22.368Z. New input includes cache creation. Cost references distinguish published API list estimates from provider-reported reference costs. Verified billed charges are Unknown. [Automated-run cost evidence](attachments/qualification/461-automated-agent-cost.json).

## Pinned effort and cost report

The automated solo and orchestrator sample has three measured turns. Its known Sol Standard API-equivalent subtotal is **$0.1754084**. The enrolled cohort has open coverage, so Project Cost is held. Billed cost and additive engagement are Unknown.

Reopen report ID `0feeb1478d08640faee709e4fff72b4e60d5cf39191eba36a9ca99baa0f0c40e` at artifact commit `52e57ed3c7ea54c473fe6b223d09000269856f2e`. [Frozen report](https://github.com/kburson/aitm/blob/52e57ed3c7ea54c473fe6b223d09000269856f2e/.aitm/stories/004/461/attachments/effort/reports/0feeb1478d08640faee709e4fff72b4e60d5cf39191eba36a9ca99baa0f0c40e.json).

## Delivery record

The automated spike published its verified receipts directly to protected planning. [Planning PR #464](https://github.com/kburson/aitm/pull/464) adds an index of that original publication and its signed evidence. [Delivery index](attachments/qualification/461-delivery-index.json) · [Original receipt publication](https://github.com/kburson/aitm/commit/e09eb4de39630e184d3c1adb90d0f00045e24e9b).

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
    "label": "Ready for Plan",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "ready-for-plan",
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
    "label": "Done",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "done",
    "terminal": true,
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

