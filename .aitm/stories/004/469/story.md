---
{
  "blocked-by": [],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/qualification/469-controlled-claude-qualification.md",
    "attachments/qualification/469-controlled-publication.json",
    "attachments/qualification/469-independent-document-review.md",
    "attachments/qualification/469-independent-source-review.md",
    "attachments/qualification/469-trusted-ci.json",
    "design/2026-12-07-claude-review-pricing.md",
    "plan/2026-12-07-claude-review-pricing-plan.md",
    "plan/project-entry.json",
    "retro/2026-12-07-delivery-sign-off.md"
  ],
  "id": 469,
  "issue": "https://github.com/kburson/aitm/issues/469",
  "kind": "story",
  "origin": ".aitm/stories/001/100/story.md",
  "parent": null,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "Extend pinned effort pricing to the Claude models used for reviews",
  "trips": []
}
---

# Extend pinned effort pricing to the Claude models used for reviews

[Issue](https://github.com/kburson/aitm/issues/469)

## Outcome

Extend the shipped pinned story effort report beyond Codex GPT-6.2 Sol Standard, starting with the Claude model and pricing tier actually used in AITM reviews. Keep the pricing basis and coverage explicit across providers.

## Acceptance

- Pin reviewed rate inputs, source date, model and tier, and use exact native request counters for the chosen Claude route, including applicable cache read and write categories. Qualify only the measured model and rate basis.
- Keep Claude and Codex API-equivalent estimates distinct from Grok's provider-reported amounts and verified billed spend. Preserve measured but unpriced usage and identify incomplete coverage.
- Prove a mixed-provider report with sanitized native receipts. Reopen existing Sol artifacts byte-for-byte and show that late observations or repricing produce a new pinned artifact. Verify compatible producer output for the agreed Core fixture and obtain independent review.

Live Core receiver qualification stays in #230. Provider billing reconciliation and broad model catalog coverage are outside scope.

[Pinned reports #458](https://github.com/kburson/aitm/issues/458) · [Core export #459](https://github.com/kburson/aitm/issues/459) · [Superseded epic #100](https://github.com/kburson/aitm/issues/100)


## Delivery

**Linked PR** [#1059](https://github.com/kburson/aitm/pull/1059). Merged to trunk and verified Done. [Delivery sign-off](retro/2026-12-07-delivery-sign-off.md)

## Agent Cost

New input includes cache creation when reported. CLI-reported Grok amounts and Claude API-equivalent comparisons use different bases. Verified billed spend and total story Actual are unknown.

| Activity | Provider / model | Cached input tokens | New input tokens | Output tokens | USD and basis | Verified billing |
| --- | --- | ---: | ---: | ---: | --- | --- |
| Implementation and internal task reviews | Codex / multiple sessions | Unknown | Unknown | Unknown | Unknown | Unknown |
| Superseded document review attempt | Grok 4.7 | 1,586,048 | 289,213 | 46,162 | 0.56046348 provider reported | Unknown |
| Document review | Grok 4.7 | 8,832 | 17,460 | 32,495 | 0.07966404 provider reported | Unknown |
| Document review, first round | Claude Sonnet 5.5 | 649 | 14,068 | 18,858 | Unknown | Unknown |
| Document review, corrected plan | Claude Sonnet 5.5 | 14,715 | 22,532 | 2,427 | Unknown | Unknown |
| Controlled review, sanitized fixture sample | Claude Opus 5.5 | 649 | 2,583 | 472 | 0.0302258 Standard Global API equivalent | Unknown |
| Controlled review, candidate confirmation | Claude Opus 5.5 | 649 | 2,585 | 444 | 0.0296818 Standard Global API equivalent | Unknown |
| Independent source review, initial pass | Claude Sonnet 5.5 | 649 | 51,766 | 29,031 | Unknown | Unknown |
| Independent source review, exact final candidate | Claude Sonnet 5.5 | 52,413 | 39,203 | 5,087 | Unknown | Unknown |

[Document acceptance](attachments/qualification/469-independent-document-review.md) · [Controlled review evidence](attachments/qualification/469-controlled-claude-qualification.md) · [Source review](attachments/qualification/469-independent-source-review.md)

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

