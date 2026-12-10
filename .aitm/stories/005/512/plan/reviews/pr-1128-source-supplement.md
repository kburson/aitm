# Independent C106 composed-source acceptance

Grok 4.7 read-only review completed by `2026-12-10T08:00:40Z` in provider session `01a25ef5-05c5-7743-969d-b813b9c712ea`.

Tested merge `5a0fae061a500b6bae60f0eea49d4e84693cb27d` and tree `49623d76b819c7b68da6a97a9e997293b8225f29`. [Trusted CI verification](../pr-1128-verifier.json) · [Core results](../pr-1128-core.json) · [Integration cap and coverage floor](../pr-1128-coverage.json) · [Verified composition](../pr-1128-supplement-composition.json)

I'll review the exact tree and supplement against the signed handoffs and the authenticated receipts, using only read-only file access.

**PASS**

Reviewed tree `49623d76b819c7b68da6a97a9e997293b8225f29` (PR #1128 tested merge `5a0fae061a500b6bae60f0eea49d4e84693cb27d`, base `a3ac6c8a9e201c5f19146722065cc395f891429f`, head `c55c638603d94967fa2d2ce489cc5e07bd6149b2`). No material source or test-assertion findings.

The patch is the EP20 aggregate of the signed landings plus four linear test-only qualification commits. Composition matches the signed handoffs: #511 `45c442ec7182e53cdae19c88d45a1ba734d1c3e6` / `a909bcf40f8b370fb1648c34d7bbe9058e63c149`, #238 `76cf2ddb1624796c80fecfe07c49e4b54af2c72d` / `b8bb7c84d974bacf5ef2afe5f59db6ae0e34f59d`, #239 `0973095989cfb101f95d02d3650e32c89e4ac1ea` / `4dcd075a23f9e1834d6858bc5204f5ba3c0c9b78`, #241 `038b5ca58ec3599f914ced88caec924455ee95fd` / `e908257d91b6a2524c3cfad904b9b9b1c993590e`. The supplement touches only the six unit files named in the C106 plan: `test_c88_hosted_refresh.py`, `test_local_completion.py`, `test_review_activation_ports.py`, `test_candidate_verification_failures.py`, `test_cli_lifecycle_authority.py`, and `test_evidence_model_boundaries.py`.

Same-target equivalence keeps the original activation and requires fresh hosted CI and a new exact C41 application. Source, target, scope, or tested-snapshot drift requires a fresh review. Unchanged scope keeps the existing review and CI. Governed push and refresh use the explicit dual-role grant. Merge requires a current non-fresh-XPR review and the exact claim. Legacy registrations have no ordered capability until `ordered_capabilities` is set, and a fenced registry still refuses the ordered route. Delivered retirement does not close the merged PR and still deletes only the source ref and worktree. Abandoned close, delete, and worktree effects stay attributed and non-replayable. Composed review re-reads the current source and binds the holder session. The replacement-holder independence cases match the documented session and provider rules. Replay of a hosted publication does not authorize a second send.

Authenticated coverage on this tree is 543/9315 integration tests (5.83%), under the 8% cap. All seven protected Core files are strictly above the #1045 90% line and branch floor. The closest is `evidence.py` branches at 120/132. The trusted verifier and Core selection bind the same base, head, tested commit, and tree.
