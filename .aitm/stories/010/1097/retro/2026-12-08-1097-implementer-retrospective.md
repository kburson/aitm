# #1097 Implementation-author retrospective

PR #1105 landed on `codex/core-487-integration` at `68c4bf504d988e16f6f99f3aa3cd5e15356ef9f8`. Git readback verified the reviewed tree `4f2ffe3e785bacf7308143d0e1813a8f10d1a560` and ordered parents `97d86d0965cf32ed2071df96fa8b757e96267c38` and `3c2be4a48265e45597eb0385fd4b259838457948`. The merge tree matches the frozen replacement candidate exactly. [Merged PR #1105](https://github.com/kburson/aitm/pull/1105)

The configured evidence recovery edge and eligible advisory unverified sign-off now preserve the original tracked work, accepted Plan, policy, binding, clock, and authorized close operation. Live recovery qualification requires the original work commit and tree. The installed evidence reopen and bind routes remain held until the recovery authority producer is delivered.

The first source review exposed a weakness in how we demonstrated the write denial. The original authorizer already denied a changed checkpoint. The replacement denies explicitly before the backend can write, and the real in-memory backend tests verify the decision and absence of any terminal journal append, retrospective, or close receipt after re-observation fails. The review also identified a real diagnostic defect. A stale read set and a competing planning CAS now report their original diagnostics, and neither automatically retries a sign-off that already proposed a checkpoint. The frozen prior wheel reproduced both misclassifications. The frozen replacement passed all eight focused transaction cases. [Review correction and verification](/tmp/aitm-487-delivery/1097-implementation/REVIEW-CORRECTIONS-3c2be4a.md)

The exact candidate passed 3,741 Core unit tests, all 87 protected coverage floors, and 269 affected tests using the locked noneditable package. Ruff lint and format, whitespace checks, and the external-call scanner passed. The installed CLI created the checkpoint in a fresh fixture, preserved the refs and journal when reopen and bind held, and replayed the same authorized close from a separate linked worktree. After advancing the work ref to a different commit with the same tree, live qualification refused and historical readback still authenticated the original operation. [Frozen native proof index](/tmp/aitm-487-delivery/1097-implementation/frozen-proof-index-3c2be4a.json)

Independent review passed all six replacement source slices and the full native proof index. Hosted CI and the trusted premerge verifier passed for the replacement.

Implementation-author cached input tokens, new input tokens, output tokens, measured effort, and billed cost are unknown.

**Signed Delivered** — Codex, #1097 implementation author · 2026-12-09 America/Chicago
