---
schema: "aitm.story/v0"
id: 1121
title: "[Core] Preserve required review findings across evidence recovery"
kind: "story"
state: done
linked-pr: "https://github.com/kburson/aitm/pull/1122"
issue: "https://github.com/kburson/aitm/issues/1121"
parent: 487
children: []
blocking: []
blocked-by: [1100]
created: "2026-12-09T23:42:57Z"
updated: "2026-12-10T00:25:32Z"
last-branch: "planning"
estimate: {"agent-hours": 2.5, "size": "S"}
priority: "P1"
origin: ".aitm/stories/004/487/plan/2026-12-09-aggregate-review-prerequisites.md"
files: {"draft": "draft.md", "events": "events.jsonl", "design": [], "plan": ["plan/2026-12-08-recovery-required-findings.md", "plan/2026-12-08-recovery-required-findings-jit.json", "plan/reviews/2026-12-08-recovery-required-findings-jit.md", "plan/reviews/2026-12-09-pr-1122-local-verification.md", "plan/reviews/2026-12-09-pr-1122-native-proof-index.json", "plan/2026-12-08-pr-1122-hosted.json", "plan/2026-12-08-pr-1122-verifier-review.json"], "attachments": []}
expansions: []
trips: []
---

# [Core] Preserve required review findings across evidence recovery

Parent #487. Repairs a verified premerge gap in #1100, a recovery prerequisite for #57 and #67.

The exact #1080 candidate `0e7337f08f1edaa22be97bd6fbf4748a76c96dbb` constructs a recovery intake view with an empty prior capsule map. A fresh independent passing review can therefore omit an earlier retained required finding. The accepted #1100 plan requires reusing ordinary review findings.

Authenticate prior typed source review capsules through the intake prefix and preserve ordinary required-finding resolution. Pin the retained capsule reads for a fresh intake and revalidate them when reading the historical intake. Authenticate existing intake operation identity and accept compatible historical operations only if the actual prior findings qualify. Preserve the installed rerun and stopped-reconstruction authorities and the current wire.

Verify the omitted-finding refusal, resolved finding path, missing/tampered retained capsule behavior and cold replay under the exact reviewed candidate. Retain the earlier failed aggregate opinion and separate source review.
