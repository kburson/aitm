---
{
  "blocked-by": [
    1100
  ],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/native-model-recovery-20261209-1121.json",
    "draft.md",
    "plan/2026-12-08-pr-1122-hosted.json",
    "plan/2026-12-08-pr-1122-native-final.json",
    "plan/2026-12-08-pr-1122-source.md",
    "plan/2026-12-08-pr-1122-verifier-premerge.json",
    "plan/2026-12-08-pr-1122-verifier-review.json",
    "plan/2026-12-08-recovery-required-findings-jit.json",
    "plan/2026-12-08-recovery-required-findings.md",
    "plan/2026-12-09-pr-1122-packet-coverage.json",
    "plan/reviews/2026-12-08-recovery-required-findings-jit.md",
    "plan/reviews/2026-12-09-pr-1122-local-verification.md",
    "plan/reviews/2026-12-09-pr-1122-native-proof-index.json",
    "plan/reviews/2026-12-09-required-findings-jit-round-1.md",
    "plan/reviews/2026-12-09-required-findings-jit-round-2.md",
    "retro/2026-12-08-1121-agent-cost.md",
    "retro/2026-12-08-1121-delivery.md",
    "retro/2026-12-08-1121-grok-usage.json",
    "retro/2026-12-08-1121-implementer-retrospective.md",
    "retro/2026-12-08-1121-landing.json",
    "retro/2026-12-08-1121-native-completion.json"
  ],
  "id": 1121,
  "issue": "https://github.com/kburson/aitm/issues/1121",
  "kind": "story",
  "origin": ".aitm/stories/004/487/plan/2026-12-09-aggregate-review-prerequisites.md",
  "parent": 487,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core] Preserve required review findings across evidence recovery",
  "trips": []
}
---

# [Core] Preserve required review findings across evidence recovery

[Issue](https://github.com/kburson/aitm/issues/1121)

Parent #487. Repairs a verified premerge gap in #1100, a recovery prerequisite for #57 and #67.

The exact #1080 candidate `0e7337f08f1edaa22be97bd6fbf4748a76c96dbb` constructs a recovery intake view with an empty prior capsule map. A fresh independent passing review can therefore omit an earlier retained required finding. The accepted #1100 plan requires reusing ordinary review findings.

Authenticate prior typed source review capsules through the intake prefix and preserve ordinary required-finding resolution. Pin the retained capsule reads for a fresh intake and revalidate them when reading the historical intake. Authenticate existing intake operation identity and accept compatible historical operations only if the actual prior findings qualify. Preserve the installed rerun and stopped-reconstruction authorities and the current wire.

Verify the omitted-finding refusal, resolved finding path, missing/tampered retained capsule behavior and cold replay under the exact reviewed candidate. Retain the earlier failed aggregate opinion and separate source review.

<details><summary>State history</summary>

```json
[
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

