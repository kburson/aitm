# AITM Core

AITM Core is the local-first workflow engine for managing stories, plans, reviews, and delivery evidence in Git. It provides the `aitm` command and the `aitm_core` Python package.

See the [Core overview and installation tutorial](https://github.com/kburson/aitm/blob/trunk/docs/learn/core-overview.md) for requirements, wheel verification, and a first workflow.

## Delivery source inventory

An installed Core checkout can read a story's verified shared planning journal
with `aitm --json evidence delivery-source STORY`. Add `--commit SHA` to read
an exact ancestor of the verified shared tip. The inventory reports native
workflow states, event and operation IDs, timestamps, and lease observations.
It lists missing boundaries explicitly. A verified leaf terminal pins the
published close receipt and its exact delivery proof.

The inventory reports external qualification as unverified. Use it with a
separate recorder checkpoint and authenticated hosted activity when evaluating
coverage for Production Actual.

## Check reconciled children before v0 migration

Run `aitm --json migrate v0 --dry-run --tip COMMIT` against the exact planning
commit. Inspect the reported deviations even when the command completes.
A `core.children.reconciled` event replaces that parent's previous child list
in file order. Its data must contain only a nonblank `basis` and a `children`
array of distinct positive integer IDs excluding the parent. An empty array
clears the list. Later additions and removals still apply. The mapper retains
the basis as evidence and never opens it.

Compare each child's parent claim with the resulting list. Missing or conflicting
claims, cycles and malformed snapshots block cutover. Preserve original evidence
and resolve discrepancies before attempting migration. An issuance hold still
protects the affected plan entry even when the cutover check passes.

## Retain explicitly approved read-only history

A Done header without a state history normally prevents migration. Use the
following procedure only for a frozen input with complete manual evidence and
separate approval. It does not create delivery credit, satisfy a dependency or
permit changes to an archived identity. Affected closeout operations hold for
native evidence. Keep the original records and all existing issuance holds.

1. Fence writers, record the exact planning tip and root, and verify restoration
   on an isolated copy. Inventory all Done records lacking a state history.
   Each needs a resolved kind and exactly three manual-bootstrap events with
   runtime_transition false, in order. Require core.epic-supplement.recorded,
   then core.spike.acceptance.recorded for a spike or core.delivery.recorded for
   other kinds, then core.evidence.recorded. Refuse unknown rows or missing proof.
2. Independently verify both sides of every relationship. Build an RFC 8785 JSON
   object with records in ascending story order and parents as sorted pairs
   [child, parent] for every existing non-epic parent. Each record contains
   story, kind, links (parent, children, blocked_by, blocking with sorted lists),
   header and events. The last two are lowercase SHA-256 digests of the original
   story.md and events.jsonl bytes. Include null parent and empty arrays as
   applicable. Prefix the lowercase SHA-256 of the canonical object with
   `read-only-`. Include exactly one such token in the proposed configuration's
   store.legacy_root.allowed_deviations alongside other required deviations.
3. Independently review the frozen evidence and the proposed declaration bytes.
   On the protected code default branch commit a regular file
   `aitm-history-approval.json` while the selected configuration still has no
   history opt-in. Use RFC 8785 canonical JSON without a trailing newline.
   Use precisely these keys, all strings.

   | Key | Value |
   | --- | --- |
   | schema | aitm.history-approval/v1 |
   | store_uuid | store.uuid |
   | code_repository, planning_repository | store.code_repository and store.repository |
   | code_ref, planning_ref | Full refs/heads/ names for store.trunk and store.branch |
   | root, tip | Legacy root commit and exact approved planning tip |
   | adapter | Legacy adapter version |
   | declaration | CommittedFile.digest for the prospective selected config |
   | workflow | SHA-256 of the configured workflow bytes |
   | pin | Complete read-only token from step 2 |

   For aitm.user.toml and aitm.default.toml the declaration digest hashes the
   ASCII string aitm.policy-selection/v1, a zero byte, the filename, another
   zero byte and the exact file bytes. For .aitm.toml hash only the file bytes.
4. In a separate reviewed change commit the declaration. Its first parent must
   contain the same approval bytes. Branch protection and independent reviews
   establish who authorized the two changes. Git ancestry alone cannot do so.
   Keep the approval file and both commits available. The two code commits
   are distinct from the planning tip. Do not use a planning file as authority.
5. Run a bound dry run with --default-branch and --planning-branch as well as
   --tip. Compare two predictions and verify every digest. Rehearse apply
   using --expected-tip, fresh-process replay and recovery before live approval.
   The receipt binds the code revision and planning prefix. On input drift,
   renew approval. On ambiguous publication inspect both refs and reconcile
   before retrying. Never force-push a shared planning ref or infer signoff.

### Recover a GitHub graduation after restart

A verified shared publication proves that the story was created. Check the
command's pending list separately. A retained GitHub graduation reports
`project-backlog:<operation>` until Core can verify the corresponding
acknowledgement and current board observation. Do not graduate the draft
again to repair a missing projection.

The installed Python entry point `aitm_core.cli.stories.handle` accepts
`projection_reader` separately from `identity_provider`. The default has no
reader. An operator must supply a trusted read-only implementation of
`providers.projection_recovery.ProjectionReader`. This interface has no
dispatch capability. Never source it from a story, request, editable Project
field or untrusted checkout.

* Resolve a pinned grant from the original publication and operation, including
  the independent actor, repository, issue, Project, item, field, option and
  expiry. Derive the option from the approved workflow mapping.
* Authenticate the exact request digest and durable success receipt in an
  independent operator journal. Require a unique claim before any host write.
  A missing reply before receipt commit requires reconciliation. Neither a
  client ID echo nor a matching status proves which operation wrote it.
* Observe the complete live target through authenticated reads. Return the
  observed coordinates and revision, including evidence that distinguishes
  changing a value away and back. Reject partial or ambiguous observations.
  Recheck authority and expiry. Report unavailable reads with OSError or
  return no proof.

A lost response after durable acknowledgement can be resolved by a fresh
read without another send. On drift, defer or use a separately authorized
verified restoration. Board status cannot be adopted as planning state.
A later lifecycle transition invalidates the original status grant. Local
projection records and the existing disposable GitHub provider keep their
own validation rules. This interface grants no production authorization.
