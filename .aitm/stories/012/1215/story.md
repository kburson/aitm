---
{
  "blocked-by": [],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "retro/2026-12-16-delivery.md",
    "retro/checks.json",
    "retro/final-verifier.json",
    "retro/post.json",
    "retro/reviews.md"
  ],
  "id": 1215,
  "issue": "https://github.com/kburson/aitm/issues/1215",
  "kind": "story",
  "origin": ".aitm/stories/012/1215/story.md",
  "parent": null,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "Track and remediate every deferred CI sweep without blocking on runner capacity",
  "trips": []
}
---

# Track and remediate every deferred CI sweep without blocking on runner capacity

[Issue](https://github.com/kburson/aitm/issues/1215)

[Issue 1215](https://github.com/kburson/aitm/issues/1215)

Extend #1213 across every independent deferred sweep. Keep ordinary story acceptance independent of runner supply.

- Monitor scheduled and manual trunk category, native platform, inventory and full wheel runs. Show per-platform freshness and open remediation on #418.
- Retry unavailable runners automatically with bounds and raise an infrastructure alert after 24 hours without successful validation. Never gate story closure on runner capacity or elapsed queue time.
- Open a deduplicated P1 defect for confirmed test failures and notify the owner. Link and reopen completed work on verified attribution only.
- Automatically revalidate merged repairs and clear only on verified passing evidence. Preserve the independent category advisory and existing native admission evidence.
- Test decision boundaries, replay and hosted operation without fabricating production failures.

Cover both manual shadow checks too, without a daily freshness expectation.
Keep the category advisory parser and ledger intact. Publish a separate
bot comment on #418. Require explicit owner attribution and verify repairs
against the merged commit before closing a confirmed defect.

**Done** · [Linked PR #1216](https://github.com/kburson/aitm/pull/1216) · [Evidence and Agent Cost](retro/2026-12-16-delivery.md)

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

