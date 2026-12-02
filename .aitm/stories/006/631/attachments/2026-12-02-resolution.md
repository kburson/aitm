## Resolution — December 2, 2026

Completed the research spike. The archived macOS suite recorded 267,003 Git starts including children. C32 and C595 were major contributors. Workflow fixtures were repeatedly publishing state, reading policy, and walking Git history to recreate preconditions. The inventory separated those repeated calls from the behavior AITM needed to verify.

Claude Opus 5.5 accepted the revised plan before the disposable macOS experiment. The probe used 35 direct Git starts and 11 child starts, with at most four in any tested command family. C32's stale lease was rejected and both exact refs were preserved. C595's custody check verified the commit, rejected a stale compare-and-swap, and read back the exact record bytes. The probe made zero GitHub requests. The static GitHub inventory identified 10 GraphQL operation shapes and one REST update. Historical per-operation counts and historical Git batch stdin remain unknown. [Experiment receipt](https://github.com/kburson/aitm/blob/a9d1aab956dc58e9f1fed9cdd7cdc1e4166b3e0b/.aitm/stories/006/631/attachments/experiment-receipt.json) · [Published findings and migration map](https://github.com/kburson/aitm/blob/a9d1aab956dc58e9f1fed9cdd7cdc1e4166b3e0b/.aitm/stories/006/631/attachments/findings.md)

**Linked implementation PR [#628](https://github.com/kburson/aitm/pull/628).** The production changes were delivered under [#627](https://github.com/kburson/aitm/issues/627). Workflow tests now use seeded state and fake Git adapters or stub process runners. The final uncapped suite recorded zero workflow Git starts and 18 total Git starts on macOS and 17 on Linux, including child processes. Both totals were below the 100-start limit. Hosted checks and the trusted verifier passed for the accepted tree. Authenticated trunk CI and portability passed after merge. The standalone probe remains reproducible research evidence. [Final qualification](https://github.com/kburson/aitm/blob/5a082aac5213a200550e5a5a352c31c3939ff26f/.aitm/stories/006/627/retro/2026-12-02-627-readiness.md) · [Delivery sign-off](https://github.com/kburson/aitm/blob/3dac54b0cc1a7c823d18c2c054e8f5b981fa0eb1/.aitm/stories/006/627/retro/2026-12-02-627-delivery-signoff.md)

## Agent Cost

| Agent or evidence scope | Observed engagement | Cached input tokens | New input tokens | Output tokens | Provider list-price estimate |
| --- | --- | ---: | ---: | ---: | ---: |
| Codex spike and closeout | Unknown | Unknown | Unknown | Unknown | Unknown |
| Claude Opus 5.5 plan reviews (2) | Unknown | 5,054 | 12,940 | 11,299 | $0.330495 |

**Actual coverage is Partial.** New input includes cache writes. The estimate comes from the two retained review receipts. Verified billing and total spike effort are unknown. Implementation cost is recorded separately under #627. [Initial review receipt](https://github.com/kburson/aitm/blob/a9d1aab956dc58e9f1fed9cdd7cdc1e4166b3e0b/.aitm/stories/006/631/plan/plan-review-initial.json) · [Accepted revised plan receipt](https://github.com/kburson/aitm/blob/a9d1aab956dc58e9f1fed9cdd7cdc1e4166b3e0b/.aitm/stories/006/631/plan/plan-review-recovery.json)
