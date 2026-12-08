FAIL

PR: 1070
base: 5299c092c8f3557393733ebcd87cc6fb1346abaa
head: a77b95b58f027aa3992ac17dd18c7be21f0df1eb
merge: 574d576946576d688cafbe3ef585057989862be6
tree: c9556fc05033705ff03bfd8740e24504f5a3dd8a
ordered_parents: 5299c092c8f3557393733ebcd87cc6fb1346abaa, a77b95b58f027aa3992ac17dd18c7be21f0df1eb

Finding 1, high. A workflow or pin drift discovered after a dispatch publication leaves a durable `sent` claim and never calls the host. `ManagedAuthority.dispatch` runs the new digest and precondition check only after `newly_published`, then raises `ManagedConflict` before `send`. The following `return None` does not send when the claim is already published. `prepare_integration_resource` always sets `workflow_digest`, so this window applies to both branch and draft. The hosted effect is absent, and a cold retry does not resend the same claim.

Trace. `ProvisioningService.provision` publishes the branch, `Publisher._push` moves the workflow, the post-publish check raises "Published dispatch requires reconciliation after scope drift.", and `host.send` is skipped. A later `provision` or `prepare_integration_resource` sees `branch.state == "sent"` and `dispatch` returns without `send`. The same sequence applies to draft after a lost response that never reached the host.

Paths. `packages/aitm-core/src/aitm_core/managed/incarnations.py` (`dispatch`), `packages/aitm-core/src/aitm_core/managed/provision.py` (`provision` dispatch call), `packages/aitm-core/src/aitm_core/managed/integration_resource.py` (`workflow_digest=profile.source.digest`). `test_workflow_drift_during_send_publication_holds_the_sent_token` locks the stuck `sent` state and does not retry it.

Finding 2, medium. Unqualified Plan routes are not required to be terminal refusals. `test_resource_gate_rejects_unqualified_plan_routes` allows `pending` or `refused` for wrong owner, upstream, unrelated and unclassified blockers, wrong state, wrong plan, missing parent, foreign resource, and session custody. A wrong-state or wrong-owner request that stays retryable `pending` still passes. That misses the charter's separation of unresolved prerequisites (`pending`) from routes outside the Plan action (`refused`).

The Plan gate itself, the undelivered sibling exclusion, the lost-response retry before publication, the advanced-head reuse path, and the zero attempt-domain writes match the tests that actually assert those outcomes. The hosted receipt names this base, head, merge, and tree. The sent-claim gap remains a merge defect.

REVIEW COMPLETE
