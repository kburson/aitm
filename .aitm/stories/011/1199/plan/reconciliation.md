# Delivery reconciliation for #1199

## Live qualification PASS · 2026-12-17

[Three signed runs, raw timing formulas, token totals and controls](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1210/plan/live.md). The private receipt inbox, board adapter and local viewer reconciled. Historical and incomplete runs remain excluded. Billing and whole-epic Actual remain unverified. No production activation, deployment or training approval. All twelve children are Done. #523 retains its separate prerequisites, baseline and training sufficiency gates. The #522 corpus still contributes zero eligible examples.

## Earlier checkpoint

**HOLD** at 2026-12-16T23:03:32.486Z. The code and controlled checks are separate from real delivery qualification. #1210 and #1199 remain open. #523 remains blocked. No activation, production board migration or historical rewrite.

[Accepted design and plan](acceptance.md) · [Activity](activity.md) · [Raw interval and token totals by response](activity.json) · [Integration checklist](delivery-checklist.md)

## Two clocks

From 2026-12-16T12:42:25.358Z through the observation cutoff, gross wall time was **10.3520 h**. The sum of observed work across actors was **4.7562 agent-hours**. At least one actor was engaged for **3.7684 h**. Concurrent effort was **0.9878 agent-hours**. The other 6.5836 h include unattended validation, waits and uncategorized gaps. These observations are partial. Overlap cannot establish savings without a comparable sequential run.

The delivery formula is the union of accepted pickup-to-acknowledgment cycles less own parking and own blocking waits outside parking and subtree work. Verified Actual is unavailable. The final endpoint has not acknowledged delivery. The 1,530.021 s coordinator gap awaiting further review authorization is included in gross. It is not treated as a verified deduction.

For each actor merge overlapping engagement intervals. Sum those lengths for effort. Merge across actors for engaged wall and subtract that from effort for overlap. One coordinator covers the entire epic. Shared coordination and independent review are each counted once. Synchronous tool waits add no agent effort.

## Agent Cost

| Contributors | Observed agent-hours | Cached input | New input | Output |
|---|---:|---:|---:|---:|
| Coordinator | 1.2590 | 118810926 | 555490 | 128257 |
| Implementers | 2.0569 | 72263145 | 1264828 | 273316 |
| Reviewers | 1.4402 | 48708 | 1203431 | 660811 |
| All | 4.7562 | 191122779 | 3023749 | 1062384 |

Grok CLI reported USD 0.279508. Claude list pricing was USD 9.966150. No verified billed total or complete Codex cost is available. These bases remain separate.

## Delivery and source verification

Combined [trunk](https://github.com/kburson/aitm/commit/0edce47af26f6db957664cc97a36cd3062af9ca2). Each row binds the reviewed head and verified merge to an identical tree. The source review is off-platform. See each checklist for exact checks, retries and earlier findings.

| Story | PR | Reviewed head | Landed | Evidence | Observed agent-hours |
|---|---|---|---|---|---:|
| [#1200](../../../012/1200/story.md) | [#1212](https://github.com/kburson/aitm/pull/1212) | [f7fca23dc4](../../../012/1200/plan/reviews/claude-f7fca23dc46f.md) | [8d3c1f322a](https://github.com/kburson/aitm/commit/8d3c1f322ab745d3722d93552fe0c1c84eab9b39) | [Checks](../../../012/1200/plan/delivery-checklist.md) | 0.6129 |
| [#1201](../../../012/1201/story.md) | [#1217](https://github.com/kburson/aitm/pull/1217) | [63b16e15c1](../../../012/1201/plan/reviews/claude-63b16e15c184.md) | [cf36a1947a](https://github.com/kburson/aitm/commit/cf36a1947a35a6170ce10829436348cdbac5a610) | [Checks](../../../012/1201/plan/delivery-checklist.md) | 0.3712 |
| [#1202](../../../012/1202/story.md) | [#1218](https://github.com/kburson/aitm/pull/1218) | [e9e80e53b1](../../../012/1202/plan/reviews/claude-e9e80e53b168.md) | [038a875c43](https://github.com/kburson/aitm/commit/038a875c433607beea835d96415065338cade132) | [Checks](../../../012/1202/plan/delivery-checklist.md) | 0.3948 |
| [#1203](../../../012/1203/story.md) | [#1219](https://github.com/kburson/aitm/pull/1219) | [13a0ecb030](../../../012/1203/plan/reviews/claude-13a0ecb03021.md) | [7b38980b7d](https://github.com/kburson/aitm/commit/7b38980b7d39aea278f59d60becf2874c8524a04) | [Checks](../../../012/1203/plan/delivery-checklist.md) | 0.1386 |
| [#1204](../../../012/1204/story.md) | [#1220](https://github.com/kburson/aitm/pull/1220) | [bf99c19554](../../../012/1204/plan/reviews/claude-bf99c195543e.md) | [f0ef06ed39](https://github.com/kburson/aitm/commit/f0ef06ed3959de557d4f419bfdea2dd3849c7682) | [Checks](../../../012/1204/plan/delivery-checklist.md) | 0.3197 |
| [#1205](../../../012/1205/story.md) | [#1221](https://github.com/kburson/aitm/pull/1221) | [bd2182ffc2](../../../012/1205/plan/reviews/claude-bd2182ffc2de.md) | [bc5d3d5051](https://github.com/kburson/aitm/commit/bc5d3d5051a6e69ecedca0252e08edb96a7c7ac7) | [Checks](../../../012/1205/plan/delivery-checklist.md) | 0.1936 |
| [#1206](../../../012/1206/story.md) | [#1222](https://github.com/kburson/aitm/pull/1222) | [f982b377c0](../../../012/1206/plan/reviews/claude-f982b377c05c.md) | [ea38ac97c8](https://github.com/kburson/aitm/commit/ea38ac97c852d55b192f2d24fa0d00e0a1542971) | [Checks](../../../012/1206/plan/delivery-checklist.md) | 0.2081 |
| [#1207](../../../012/1207/story.md) | [#1223](https://github.com/kburson/aitm/pull/1223) | [e2cf77b8d0](../../../012/1207/plan/reviews/claude-e2cf77b8d013.md) | [dff49a53ee](https://github.com/kburson/aitm/commit/dff49a53ee15022f213ae160bc7c1841fce10970) | [Checks](../../../012/1207/plan/delivery-checklist.md) | 0.5508 |
| [#1208](../../../012/1208/story.md) | [#1224](https://github.com/kburson/aitm/pull/1224) | [7de9db0d3d](../../../012/1208/plan/reviews/claude-7de9db0d3d85.md) | [14c714efeb](https://github.com/kburson/aitm/commit/14c714efeba50eeb256dec5bb2438f13650aaa7c) | [Checks](../../../012/1208/plan/delivery-checklist.md) | 0.2003 |
| [#1209](../../../012/1209/story.md) | [#1225](https://github.com/kburson/aitm/pull/1225) | [942ad693c3](../../../012/1209/plan/reviews/claude-942ad693c30a.md) | [083e544de5](https://github.com/kburson/aitm/commit/083e544de584f0bddaca93f3b9c9e531a0060432) | [Checks](../../../012/1209/plan/delivery-checklist.md) | 0.1871 |
| [#1210](../../../012/1210/story.md) | [#1227](https://github.com/kburson/aitm/pull/1227) | [38338f8a47](../../../012/1210/plan/reviews/claude-38338f8a47bf.md) | [0edce47af2](https://github.com/kburson/aitm/commit/0edce47af26f6db957664cc97a36cd3062af9ca2) | [Checks](../../../012/1210/plan/delivery-checklist.md) | 0.2059 |
| [#1211](../../../012/1211/story.md) | [#1226](https://github.com/kburson/aitm/pull/1226) | [91229006a7](../../../012/1211/plan/reviews/claude-91229006a70b.md) | [3c599d54ed](https://github.com/kburson/aitm/commit/3c599d54ed2d3e126e676d466020821120fcbb9f) | [Checks](../../../012/1211/plan/delivery-checklist.md) | 0.1140 |

## Qualification and deferred work

[Controlled worksheet and hold](../../../012/1210/plan/qualification.md) · [Board reconciliation](../../../012/1208/plan/projection.md) · [History selection](../../../012/1211/plan/selection.md)

The operator needs independently registered real sequential, isolated parallel with handoff and shared-batch runs. Preserve independent pickup and receipt times, assignments and releases, provider receipts, concurrent approval, review and CI, interruption and post-merge retry. The controlled board requires exclusive authority and atomic readback. Hosting parity for #257 and #259 remains deferred. No estimator activation follows from zero qualified historical samples.

## Integration findings

The final reviewed candidate passed 4,738 Core unit tests. The merged tree passed 26 qualification tests, two optional-provider checks, 18 legacy board and delivery tests, pinned board readback and the private Chrome historical and demo checks. The 57 viewer tests and 69 installed history tests passed before the comparator merge, which changed only Core qualification and its tests. History rejected an initial source-path override as designed. The browser harness used its installed Playwright dependency and the matching builder revision.

All 50 comparable numeric values agreed across three positive fixtures. The incomplete case withheld both clocks. The four viewer payloads contained 113 measures including nine direct usage and cost measures also shown in inclusive scope. The billed case correctly withheld board Cost at mismatched cutoffs. Positive equal-cutoff billing, live latency and production authority remain unverified. Manual cross-package replay and real evidence requirements are in the [worksheet](../../../012/1210/plan/qualification.md). Shared work appears in scoped totals without a dedicated viewer interval lane.

The private #522 replay excluded all 1,709 records. The [timing](../../../002/257/story.md) and [pricing](../../../002/259/story.md) stories received controlled fixtures. No real publication, estimator input, native installation change or historical reassignment was made by this reconciliation.

## Validation exceptions

- GitHub auto-closed #1200 from an intermediate commit before post-merge validation. Project completion followed verification. See [delivery evidence](../../../012/1200/retro/delivery.md).
- Earlier local runs include a packaging guard in an editable environment for #1204 and incomplete output for #1205. Neither counts as a complete pass. The corresponding exact reviewed candidates passed hosted checks.
- Local macOS watcher failures on #1202 and #1206 also occurred on baseline. Intermittent Usage inventory failures on #1203, #1204, #1207 and #1211 passed on unchanged candidates after retry. Review the individual checklists before relying on repeatability.
- The independent source reviews used direct CLI receipts. They did not submit native GitHub approvals. Coordinator and reviewer clocks are partial, and the tool-free Claude API placement is approximate.
