I will read the offloaded exact-delta ranges through the end marker before judging the tree.

FAIL

PR 1064
base: cb44090915a338f37ed6a7f91197acafaba40c3e
head: c63d2e83f764034e30c86c766da9fdbf845a3689
merge: 68c88bf3685a5599a854a30745ecd315abed0ba4
tree: f096cc8174f0554acc02be7cb2589fd2f28bbb37
ordered_parents: cb44090915a338f37ed6a7f91197acafaba40c3e, c63d2e83f764034e30c86c766da9fdbf845a3689

Finding 1, high. A verified transition-preparation publish followed by a lost effect acknowledgement cannot be retried. `prepare_transition` in `packages/aitm-core/src/aitm_core/machine/preparation.py` treats identical retained bytes as unpublished and builds `intent.operation()` with `ReadExpectation(path=self.path, digest=None)`. After the first call publishes that blob and the effect returns `None` or raises `OSError` / `UnavailablePort`, the story stays in plan and the intent file is already on the snapshot. The next `transition` call loads that same snapshot, sees `retained == intent.content`, and issues the same create-if-absent operation. A CAS that honors `digest=None` returns `CONFLICT`. That result is stored as `failure` and returned before `request.effect`. Every later retry hits the same bytes and the same absence precondition, so the effect never runs. `test_restarted_retry_preserves_stable_intent_after_missing_acknowledgement` only passes because its `apply` stub forces `PublicationOutcome.VERIFIED` and does not enforce the absence pin. The correct retry is to accept identical retained content, skip the create, repin, and run the effect once.

Finding 2, high. Parent admission is published before the child reservation exists. `ProvisioningService.provision` in `packages/aitm-core/src/aitm_core/managed/provision.py` calls `_parent(..., admit=True)` and only then `managed.reserve`. `RetirementAuthority.admit` appends the dependent through `ManagedAuthority._advance` immediately. If reserve then loses to another incarnation, or publication of the reservation fails closed, the parent slot already contains that dependent. `readiness` holds with `dependents-unresolved` until `resolve` writes a proof for an operation that has no reserved resource. Two concurrent provisions of different incarnations for one role can both pass `_scope` while the slot is empty, both admit, and only one reserve wins. The loser leaves a permanent fence blocker. Admission and reservation need one published outcome, or a failed reserve must not leave a new admission.

REVIEW COMPLETE
