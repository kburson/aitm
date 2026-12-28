---
schema: "aitm.story/v0"
id: 1457
title: "Enable authorized real delivery"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1457"
parent: 1455
rank: 20
priority: "P1"
children: []
blocking: [1458]
created: "2026-12-25T19:03:06Z"
estimate: {"agent-hours": 10, "size": "M"}
files: {"draft": null, "events": "events.jsonl", "design": ["design/configured.md", "design/delivery.md", "design/namespace.md", "design/workflow.md", "plan/remaining/design.md"], "plan": ["plan/configured.md", "plan/index.md", "plan/delivery-checklist.md", "plan/delivery.md", "plan/results.md", "plan/authorization.md", "plan/namespace.md", "plan/configured-results.md", "plan/preview/results.md", "plan/workflow-direction.md", "plan/workflow.md", "plan/workflow-results.md", "plan/remaining/plan.md", "plan/remaining/results.md", "plan/fixture-preview/results.md", "plan/approval-a/qualification.md"], "attachments": []}
expansions: []
trips: []
blocked-by: []
last-branch: "planning"
updated: "2026-12-26T14:15:40Z"
---

# Enable authorized real delivery

## Approval A · 26 December 2026

Qualified the installed route on disconnected copies. Both simulated subjects completed all checks. The owner selected the Blocked-By preview for future delivery. No real subject was issued and the feature has not shipped. [Fixture results](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1457/plan/fixture-preview/results.md) · Linked PRs [#1462](https://github.com/kburson/aitm/pull/1462) and [#1463](https://github.com/kburson/aitm/pull/1463). Live activation remains stopped pending independent Project access and safe refinement writes.

[Approval A evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1457/plan/approval-a/qualification.md) · [Direct Grok 4.7 High XPR](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1457/plan/approval-a/reviews/qualification/validation.txt)

Partial Actual through 2026-12-26T14:15:10Z includes about 295 elapsed minutes across measured windows, including waits and overlapping closeout time. Project Cost is the known XPR subtotal. Author usage and billed amounts are unknown.

## Agent Cost

| Participant | Duration ms | Cached input | New input | Output | Provider USD | Billed USD |
|---|---:|---:|---:|---:|---:|---:|
| Codex author and responder | unknown | unknown | unknown | unknown | unknown | unknown |
| Grok 4.7 High design-child | 355309 | 60928 | 60883 | 28157 | 0.10919848 | unknown |
| Grok 4.7 High design-config | 369220 | 17664 | 58478 | 34588 | 0.11332744 | unknown |
| Grok 4.7 High design namespace | 319685 | 36096 | 41241 | 25335 | 0.08586360 | unknown |
| Grok 4.7 High plan-child | 341965 | 17664 | 52338 | 28281 | 0.09628596 | unknown |
| Grok 4.7 High plan-config | 363237 | 17664 | 59854 | 31943 | 0.10886732 | unknown |
| Grok 4.7 High plan namespace | 373397 | 8832 | 19135 | 33193 | 0.08222696 | unknown |
| Grok 4.7 High results-child | 170476 | 8832 | 17481 | 17415 | 0.04891512 | unknown |
| Grok 4.7 High results ports | 125558 | 8832 | 27454 | 15175 | 0.05112716 | unknown |
| Grok 4.7 High source | 391621 | 189056 | 81462 | 29692 | 0.14810536 | unknown |
| Grok 4.7 High preview design | 146914 | 28288 | 20050 | 12026 | 0.04297600 | unknown |
| Grok 4.7 High preview plan | 104937 | 8832 | 11227 | 10551 | 0.03065984 | unknown |
| Grok 4.7 High preview results | 160637 | 8832 | 27215 | 14037 | 0.04864312 | unknown |
| Grok 4.7 High workflow design | 346526 | 32128 | 33588 | 26747 | 0.08286548 | unknown |
| Grok 4.7 High workflow plan | 548253 | 69888 | 84054 | 50309 | 0.17166804 | unknown |
| Grok 4.7 High workflow subject design | 81736 | 28416 | 17285 | 9926 | 0.03683356 | unknown |
| Grok 4.7 High workflow subject plan | 145681 | 28928 | 24209 | 15535 | 0.05307128 | unknown |
| Grok 4.7 High workflow subject leaf design | 85795 | 8832 | 11310 | 8356 | 0.02623848 | unknown |
| Grok 4.7 High workflow results | 328441 | 45696 | 73237 | 31534 | 0.12189884 | unknown |
| Grok 4.7 High PR #1463 | 378675 | 8832 | 25688 | 35404 | 0.09119344 | unknown |
| Grok 4.7 High continuation design | 169998 | 8832 | 12736 | 17674 | 0.04621688 | unknown |
| Grok 4.7 High continuation plan | 298653 | 31488 | 33044 | 27160 | 0.08322928 | unknown |
| Grok 4.7 High first child plan | 110413 | 8832 | 12004 | 8834 | 0.02768552 | unknown |
| Grok 4.7 High structured child plan | 112870 | 8832 | 12577 | 10010 | 0.0304742 | unknown |
| Grok 4.7 High continuation results | 114987 | 8832 | 26878 | 16370 | 0.05317328 | unknown |
| Grok 4.7 High fixture design | 158706 | 8832 | 14260 | 13954 | 0.0396644 | unknown |
| Grok 4.7 High fixture plan | 373389 | 17664 | 54825 | 29528 | 0.10052100 | unknown |
| Grok 4.7 High fixture preparation | 316847 | 31232 | 39992 | 28995 | 0.09165380 | unknown |
| Grok 4.7 High fixture source | 259178 | 566144 | 95116 | 22611 | 0.20704980 | unknown |
| Grok 4.7 High fixture results | 212158 | 8832 | 28340 | 21625 | 0.06488764 | unknown |
| Grok 4.7 High qualification round 1 | 118766 | 8832 | 13151 | 11908 | 0.03473644 | unknown |
| Known XPR subtotal | 7384028 | 1342592 | 1089112 | 666873 | 2.32925772 | unknown |

Provider-reported XPR runs including packet retransmission. Unknowns are excluded from totals. These durations do not measure active author time. See the review records for individual rounds.

Provider-reported new input excludes separately counted cache reads. Output includes reasoning. Durations may overlap. Exact active engagement, Codex usage and billing are unknown.

[Design](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1457/design/delivery.md) · [Plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1457/plan/delivery.md)

Parent #1455 · Rank 20 · P1 · 10 agent-hour cap

[Design](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1455/design/delivery.md) · [Plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1455/plan/delivery.md)

## Historical notes superseded by Approval A

## Disconnected continuation · 26 December 2026

**Open in Dev.** [Both fixture subjects reached Dev](plan/remaining/results.md). The child lacked a verified candidate. The parent still has an undelivered child. [Reviews and measurements](plan/remaining/README.md). No live delivery or feature authority.

## Workflow correction · 26 December 2026

**Open in Dev.** [Owner correction](plan/workflow-direction.md) · [Accepted design and plan](plan/index.md#configurable-workflow-correction) · [Disconnected planning exit](plan/workflow-results.md). The workflow correction landed in [PR #1463](https://github.com/kburson/aitm/pull/1463) with [exact-head XPR and landing proof](source/reviews/1457-source-xpr-02/README.md). The packaged eight-state walk passed. The simulated child reached readiness and both parent exit checks passed without taking the successor. No live authority or later milestone credit.

## Earlier disconnected rehearsal · 26 December 2026

The owner selected the Blocked-By preview. [The rehearsal stopped at Planning](plan/preview/results.md). The parent requires an issued child to enter Dev and the configured issuer requires the parent in Dev to create that child. Keep #1457 open. No live approval or feature budget. [Direct reviews and evidence](plan/index.md#blocked-by-preview).

## Delivery progress · 25 December 2026

**Open in Dev.** [PR #1462](https://github.com/kburson/aitm/pull/1462) merged as c3288a95b after [independent source XPR](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1457/source/reviews/1457-source-xpr-01/README.md). The configured adapter and namespace readback are installed on disconnected copies. Two lost board replies recovered without duplicate writes. [Results and remaining checks](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1457/plan/configured-results.md) · [Review index](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1457/plan/index.md).

At that time the owner had yet to select the rehearsal subject. No feature spending, real issuance, production activation or live exception is included. The ten-hour cap applies to all #1457 work under the latest decision. Earlier records below remain historical.

## Owner decision · 25 December 2026

Remove the separate disposable hosted pilot from #1402. Rehearse the exact installed route on disconnected copies, then demonstrate one real eligible parent and leaf under separate live approval. All fourteen checks, terminal validation, recovery, evidence and independent readbacks remain required. Preserve prior pilot records as history. Any safety property still requiring hosted proof stops activation.

Proceed with [#1457](https://github.com/kburson/aitm/issues/1457) under the [reviewed configuration plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1457/plan/configured.md). The owner authorizes up to **10 active agent-hours** for #1457 alone, superseding its four-hour stop and the earlier planning hold. Retain Grok 4.7 High XPR. No scope expansion, separate feature budget, real-target write exception, activation or live delivery approved.

## Configuration replan · 25 December 2026

[Revised design](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1457/design/configured.md) · [Revised plan and #1402 forecast](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1457/plan/configured.md) · [Independent XPR records](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1457/plan/index.md)

Grok 4.7 High accepted both revisions in round two. Use the same configured GitHub path for every customer, including AITM. Keep all secrets outside the distribution. Prove the configured route can issue, link, publish, recover and close before live use.

The earlier estimate and refusal below record the pre-approval decision. The authorized work is the reviewed configured path only.

## Prior admission record

**On hold in Dev.** Generic offline admission failed for two independent reasons. The installed issuers reject the repository identity and terminal dispatch refuses the real repository or Project. No feature choice can fix these restrictions. No live pair selected, no implementation extension approved. [Results](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1457/plan/results.md) · [XPR and evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1457/plan/index.md)

[Fixture-only rehearsal results](plan/fixture-preview/results.md) · [Review and evidence index](plan/fixture-preview/README.md)

## Acceptance and execution

3–4 h. No predecessor. Identify one eligible non-bootstrap parent with one useful leaf independent of #1402, #1455 and the gated wave. Both subjects must individually be independent of #1402, #1455 and the gated wave, with neither epic eligible as a subject. Require a closeable parent with exactly one unfinished required leaf, all other required descendants complete with current evidence and all dependencies satisfied for both. Test this predicate on the proposed intake and against the live graph and identify an owner-designated pair before subject operations. Reserve creation for authorized installed issuance. No fabricated work. Trace installed entry points for parent draft, plan entry, Project membership, fields, publication, transitions and close through the configured GitHub adapter. Account for each effect and independent reader. Check existing supported routes first. Keep the default real-target refusal. If a narrow supported implementation is feasible within the cap, limit changes to the selected route, with no global switch or bypass. Stop if no safe route fits.

On disconnected copies exercise the actual installed path with fake external transport only, exact repository and Project coordinates, separate writer and authenticated signing reader. Require signed, expiring, operation-specific authority bound to actor, subject or stable issuance identity, expected prior state, intent digest, policy and destination. Refuse wrong or expired bindings, stale observations and missing grants before send. Persist claims before dispatch. Drop replies after effects, restart and recover by independent observation. Prove one effect each, no uncertain resend, hold ambiguous observations and zero writes when already correct. Exercise missing proof before close. Verify signed receipts, Git and GraphQL reads, and unchanged outside scope. Deliver a command and effect matrix, tests, recovery proof and exact route qualification. Require fresh production authorization later.

Apply the common controls in the accepted plan. No authority for live activation or subject operations. A hold leaves this story open.
