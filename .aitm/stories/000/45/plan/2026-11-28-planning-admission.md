# C38 Planning admission

Project 24 moved #45 from Ready for Planning to Planning and the coordinator read back the open issue at `2026-11-28T21:30:23Z`. Parent #482 remains in Dev under [its published checkpoint](https://github.com/kburson/aitm/blob/7a9666861ed914cc5c3d13c7d67d9f0788ccbdb0/.aitm/stories/004/482/plan/2026-11-28-dev-admission.md).

The [C38 implementation plan](../../2/plan/core-implementation-plan.md#c38-source-review-evidence-and-effective-pass-activation) and its configured-workflow amendment apply at rank 20 and 4 agent-hours. #38, #42 and #77 are Closed/Completed and Done. Their source is in exact EP13 integration base `298467edb41cba639faa6f9283c5351fd0b4c4a9`, including the [verified C73 landing](../../77/retro/2026-11-28-77-delivery.md).

1. Test and compose C73 bundle validation with durable review evidence retention. Pin the attempt, current policy and authoritative binding history. Refuse malformed, unavailable or stale evidence and preserve prior findings.
2. Test early retention and eligible Review activation separately. Commit effective review and its clock boundary atomically, with C31 preflight after retention and on every CAS retry. Prove current invalidation and clock resumption on source drift or rework.
3. Use the required installed Core route and durable store proof as the external contract. Use deterministic unit cases for policy, evidence and state outcomes. Supply explicit typed guard registration only where needed in fixtures. Keep production missing required edges unavailable. #47 owns transformation planning and C99 owns same-target review equivalence.
4. Verify the Core and repository suite on the exact draft leaf candidate, collect the full unique hosted Linux node counts for both packages, and perform trusted verification before readiness and independent post-readiness review.

This is manual bootstrap evidence. Runtime transition and implementation clock are both false.
