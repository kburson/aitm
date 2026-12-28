---
schema: "aitm.story/v0"
id: 1215
title: "Track and remediate every deferred CI sweep without blocking on runner capacity"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1215"
parent: null
children: []
blocking: []
blocked-by: []
created: "2026-12-16T15:52:27Z"
updated: "2026-12-16T16:23:54.596310Z"
last-branch: "planning"
priority: "P1"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
---

# Deferred sweep monitoring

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
