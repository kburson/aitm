# #1455 delivery records

[Design](../design/delivery.md) · [Verified ranks](ranks.csv)

Codex author and responder. Grok CLI 4.7 High independent XPR, fresh session per artifact, 20 rounds each. Declared manual assurance. Effort is the CLI selection, without separate attestation. Original transport metadata remains private. Acceptance is limited to the named bytes.
- [design verdict](../design/reviews/1455-design-xpr-20261225T1847Z-direct/reviewer-response-1.md) · [validation](../design/reviews/1455-design-xpr-20261225T1847Z-direct/validation.txt)
- [plan verdict](../plan/reviews/1455-plan-xpr-20261225T1847Z-direct/reviewer-response-3.md) · [validation](../plan/reviews/1455-plan-xpr-20261225T1847Z-direct/validation.txt)
## Agent Cost

| Participant | Duration ms | Cached input | New input | Output | Provider USD | Billed USD |
|---|---:|---:|---:|---:|---:|---:|
| Codex author and responder | unknown | unknown | unknown | unknown | unknown | unknown |
| Grok 4.7 High design round 1 | 274451 | 8832 | 13839 | 22756 | 0.0573342 | unknown |
| Grok 4.7 High plan round 1 | 337116 | 8832 | 15336 | 26768 | 0.06653664 | unknown |
| Grok 4.7 High plan round 2 | 163485 | 24064 | 32151 | 12229 | 0.05090072 | unknown |
| Grok 4.7 High plan round 3 | 74708 | 56192 | 17488 | 5906 | 0.03349272 | unknown |
| Known subtotal | 849760 | 97920 | 78814 | 67659 | 0.20826428 | unknown |

Provider-reported new input excludes separately counted cache reads. Output includes reasoning. Durations may overlap. Exact active engagement, Codex usage and billing are unknown.

[Accepted implementation plan](delivery.md)

## Delivery tracking

| Rank | Child | Agent-hours | Requires |
|---|---|---|---|
| 10 | #1456 Make existing planning history usable | 3–4 | None |
| 20 | #1457 Enable authorized real delivery | 3–4 | None |
| 30 | #1458 Activate the installation | 2–3 | #1456, #1457 |
| 40 | #1459 Deliver the selected leaf | 3–4 | #1458 |
| 50 | #1460 Deliver the selected parent | 2–3 | #1459 |

Rollup 13–18 active hours. Feature implementation has a separate budget. Separate authorization required for live activation and delivery.

## Current delivery decision · 25 December

Open in Dev. The five children are refined. Grok 4.7 High accepted the exact design and plan and independently reviewed the two holds below. Neither child has earned delivery credit.

- #1456 · [Two disconnected conversions and recovery](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1456/plan/results.md) passed mechanically. One superseded relationship returns. [Two additional observations on a private copy](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1456/plan/alternative/README.md) removed just that edge. No shared change authorized.
- #1457 · [Installed checks](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1457/plan/results.md) reached two explicit pilot restrictions. [Host scope](https://github.com/kburson/aitm/blob/de361838e013d515e5b03465ed770abb936ccf3c/packages/aitm-github/src/aitm_github/host.py#L41-L52) requires a disposable repository name. [Terminal](https://github.com/kburson/aitm/blob/de361838e013d515e5b03465ed770abb936ccf3c/packages/aitm-github/src/aitm_github/adoption.py#L225-L251) rejects new sends to the repository or Project 24. These are local checks, independent of GitHub permissions. The combined change estimate exceeds the four-hour cap. No increase authorized.
- #1458–1460 stay Ready for Planning. No live subject selected. [Advisory comparison](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1457/plan/subject-options/assessment.md) has no approval credit. Defer subject selection until a supported route fits. No dependency on #1461.

The next scope decision concerns authorization of a narrowly supported installed route or continued hold. No live activation or feature spending follows. The original proposal below remains historical.

[Owner authorization superseding the pilot and #1457 budget hold](../../1457/plan/authorization.md)
