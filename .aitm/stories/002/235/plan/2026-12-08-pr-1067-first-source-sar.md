FAIL

PR 1067
base: 19bb4ec49a0711ad2fec9bb3e4642079334b654b
head: 2b3552cc914d187db871b3b024151192aae7163d
merge: ca95c587248073ab6130237b010c0729dc168327
tree: cff575bb22990e9952ad7197e6d5b52a546ee4d1
ordered_parents: 19bb4ec49a0711ad2fec9bb3e4642079334b654b, 2b3552cc914d187db871b3b024151192aae7163d

The hosted receipt matches these pins and the new entry point, reducer, effective `delivery_target`, and shared-store replay test are present. The branch-backed publication path does not meet the C82 pin and reservation rules.

**High.** `packages/aitm-core/src/aitm_core/managed/targets.py` `_parent_scope` drops the relationship and plan pins on the only path that publishes a branch-backed target. After it loads `parent_read` and `plan_read`, a parent with `integration_owner` returns only `issued.reads`. `backfill_target` then builds the CAS set as `(story_read, *managed_reads, *parent_reads)`. The pure-aggregate return is `(parent_read, plan_read)`; the branch-backed return is not. A concurrent parent `core.link.changed` or accepted-plan replacement is outside the operation read set unless `assess_issued_entry` happens to repeat those paths. C82 requires the relationship, the scope, and the absence of the next resource revision to be pinned. The managed test only asserts the incarnation path and `revision+1` absence.

Trace: story 18, parent 16, `integration_owner` set, reciprocal children, live settled incarnation, `target_incarnation="live-generation"`. `_managed_scope` pins source and target slots. `_parent_scope` reads the parent log and plan, then discards both and returns `issued.reads`. `mutate` can verify that smaller set.

**Medium.** The same function does not prove the integration owner's current reservation when the graduated story is that owner. If `life.graduation.source_id == f"{parent}:{scope.integration_owner}"` and `request.target == scope.upstream`, a missing owner blob (`target is None`) is accepted. `_managed_scope` also continues when the source key has no incarnation (`own is None`). No sent-claim hold and no settled-branch proof run. C82 requires the accepted owner, its current reservation, and a positively observed target before publication. Observation of `request.target` still runs later; reservation is optional on this path. The unit fixture only covers a child whose `source_id` is `older-issue`, so this owner path is untested.

What holds: graduation stays immutable; `LifecycleState.delivery_target` prefers `target_backfill`; the reducer rejects a second or terminal backfill and identical refs; publication is one `core.delivery.target-backfill` v1 append through `mutate`; self, unauthorized, absent observation, foreign readback, conflicting declaration, and a `sent` branch claim do not publish. The shared-store test keeps the first observation on cold replay. Those do not close the two gaps above.

REVIEW COMPLETE
