# C73 Planning admission

The open native issue moved from Ready for Planning to Planning and was read back at `2026-11-28T21:15:21Z`. Parent #482 was verified in Dev with its [published checkpoint](https://github.com/kburson/aitm/blob/7a9666861ed914cc5c3d13c7d67d9f0788ccbdb0/.aitm/stories/004/482/plan/2026-11-28-dev-admission.md) before this change.

The parent [C73 implementation plan](../../2/plan/core-implementation-plan.md#c73-source-review-envelope-and-independence-validation) remains in scope at rank 10 and 3 agent-hours. #8, #12, #21 and #32 were read back Closed/Completed and Done. Their delivered source is in the exact integration base `580a73aebaf69bd27eb7f401fb76213a45876318`.

1. Write deterministic tests for the strict versioned JSON envelope, both exact source kinds, normalized response paths, retained byte and immutable record identity checks.
2. Implement and test validation of authoritative attempt/binding history, explicit unchanged-source recovery lineage and participant independence using the C57 topology contract. Require policy-permitted assurance, actual observation proof for provider claims, and resolved required findings for a pass.
3. Verify the owned suite, affected Core contracts and Ruff. Use the draft leaf PR against the exact EP13 integration base for both hosted qualifications and trusted verification before ready. Obtain post-readiness independent source review and verify exact landing before progressing to #45.

This is manual bootstrap evidence. Runtime transition and implementation clock are both false.
