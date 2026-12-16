# Delivery of #1200

[PR #1212](https://github.com/kburson/aitm/pull/1212) merged at 2026-12-16T16:02:49Z on [trunk](https://github.com/kburson/aitm/commit/8d3c1f322ab745d3722d93552fe0c1c84eab9b39). The reviewed head `f7fca23dc46f8ba72248e6c5a77cb5734143418f` and landed tree both resolve to `58b355e2f1f70b5fc88b8c3708117faf7c456d41`. [Implementation signoff](signoff.md) · [CI and reviews](../plan/delivery-checklist.md)

Trunk checks passed. [Sync Blocked-By](https://github.com/kburson/aitm/actions/runs/49841368494) · [Sync Blocked-By](https://github.com/kburson/aitm/actions/runs/49841015412) · [Sync Blocked-By](https://github.com/kburson/aitm/actions/runs/49840717779) · [Private GitHub provider](https://github.com/kburson/aitm/actions/runs/49840711939) · [Private history](https://github.com/kburson/aitm/actions/runs/49840712206) · [Private Agent Cost](https://github.com/kburson/aitm/actions/runs/49840712155) · [Private TIA](https://github.com/kburson/aitm/actions/runs/49840712026) · [Private viewer](https://github.com/kburson/aitm/actions/runs/49840712080) · [CI](https://github.com/kburson/aitm/actions/runs/49840712010)

GitHub issue closure was observed at 2026-12-16T16:02:51Z. This is distinct from final post-merge checks, signoff and Project reconciliation.

## Agent Cost

| Actor | Cached input | New input | Output | Observed seconds | Reported or list USD | Billed |
|---|---:|---:|---:|---:|---:|---|
| worker-1200 | 13332509 | 139976 | 36031 | 1116.769 | Unknown | Unknown |
| review-1200-1 | 1536 | 42977 | 222 | 1.408 | 0.02993836 | Unknown |
| review-1200-2 | 8832 | 30793 | 14598 | 211.67 | 0.0522206 | Unknown |
| review-1200-3 | 8832 | 32533 | 19579 | 259.699 | 0.06356504 | Unknown |
| review-1200-4 | 8832 | 33630 | 23726 | 158.114 | 0.07277088 | Unknown |
| review-1200-5 | 8832 | 36136 | 17127 | 228.472 | 0.061013 | Unknown |
| claude-1200-f7fca23dc46f | 658 | 54525 | 31541 | 230.445 | 0.5335718 | Unknown |
| Known subtotal | 13370031 | 370570 | 142824 | 2206.577 | Mixed bases | Unknown |

Partial timing through 2026-12-16T16:06:19.191Z. First worker task 2026-12-16T12:44:46.561Z through merge was 3.3007 elapsed hours. Direct worker and reviewer activity including signoff was 0.6129 agent-hours with 0.6129 hours of engaged wall. Coordinator, CI and shared work remain separate. No verified terminal delivery acknowledgment exists in this bootstrap record. Preserve missing Actual and billed amounts as unverified. [Clock method](../../../011/1199/plan/activity.md) and [per-response tokens and intervals](../../../011/1199/plan/activity.json) record the underlying arithmetic. Grok amounts are CLI-reported and Claude amounts use list pricing.

The intermediate commit f866839ec used GitHub closing language in its subject. GitHub closed the issue automatically before post-merge checks. Project status remained In review until verification. Use neutral commit subjects going forward. No Usage native selectors changed. Full native wheel and cross-platform inventory remain scheduled under #1213.
