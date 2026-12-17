# #1237 · Independent implementation review 1

[PR #1242](https://github.com/kburson/aitm/pull/1242) · [Candidate](https://github.com/kburson/aitm/commit/bd1495e9f989cb44cc0e08a8d7f0c5a5313d955d) · [Disposition](implementation.md)

Grok CLI requested `grok-4.7` and reported `grok-4.7-build`. Read-only whole-branch review against `34bfe4994817853fdcf930a6446b506b505dee48` with the story, accepted specification and plan. No agent delegation, shell or web tools. Only the final response and review metadata are retained here.

- Tree `6e98cd3170e4a4e6c0fd663e24b9119b058e1084`
- Session `01a28648-01b5-73a0-8b69-5a43b004fd1a`, request `9e6eb079-a4a5-47ea-8910-a83545d147cb`, stop `end_turn`
- Cached input 136,192, new input 58,822, output 25,450, reported USD 0.1150696. Billing unknown.

## SHA-256

- candidate.diff `82f705d52037eeded514b376ce2d4d1bdf4af1f7ad686c1d1f76b6dcddc20352`
- request `98e07a83433ef523d073c99c2bb9d22c95047751022af1af432f900977c0b89f`

## Reviewer response

I'll review the full candidate diff against the story and design, starting with the omitted middle sections.

## REQUEST_CHANGES

Scope reviewed: the full candidate diff from `34bfe4994817853fdcf930a6446b506b505dee48` to `6e98cd3170e4a4e6c0fd663e24b9119b058e1084`, including the GitHub workflow, docs, Core housekeeping, machine, signoff, delivery, recovery, setup, store, and `aitm-github` adapter sections, through `END-1237-DIFF`. Tests were not executed.

### 1. A claimed send is never probed on resume

`packages/aitm-core/src/aitm_core/housekeeping/operations.py`, `_one` (the `elif record != encode(proposal)` branch, about line 148).

After `state: claimed` is stored, any later process raises `Hold` before `observe`. A crash after a successful `apply` and before `confirmed` cannot adopt the write. A crash after the claim and before a send cannot be distinguished either, so a proved miss cannot be retried.

Counterexample: `apply` updates Actual to `1.5` and the process dies before `fresh()`. The provider already has `1.5`. The next `reconcile` sees the claimed record, raises, and never confirms. The same stuck path happens when the adapter was never called.

Fix: on a claimed record, reobserve first. If the value and version match `desired`, mark `confirmed` and continue. If the prior version is unchanged and the send was never started, allow one new claim. Hold only when the version moved somewhere else.

### 2. Ordinary transitions evaluate the wrong outcome and can run exit updates twice

`packages/aitm-core/src/aitm_core/housekeeping/routes.py`, `stage` (default `outcome="open"`, and `restricted` is `outcome != "open"`). `packages/aitm-core/src/aitm_core/machine/transitions.py`, `_evaluate`: `stage(...)` runs when `preparing=True`, then the commit pass calls `_evaluate(..., execute=True)` again.

`dispose` and `close_route` pass a real disposition. The machine path does not. Every normal move is scoped as `open` and `restricted=True`, so `update-disposition` has no mapping, retrospective and signoff are checked against `open`, and a dependent blocker write is refused. Exit slots also run in the prepare pass. The effect journal is then `confirmed`, and the commit pass treats that as a changed claim and fails the transition.

Counterexample: Review `onExit` contains `core.closeout.update-actual`. Prepare writes Actual and confirms the effect. The later commit pass raises `claimed or changed target` even though the value is correct. A Done entry reached through `transition` rather than signoff blocks on disposition because the scope outcome is `open`.

Fix: pass the authorized outcome into `stage`, and set `restricted` only for recovery and explicit disposal. Run each selected slot once, after preparation, and feed already confirmed exit results into the commit walk instead of invoking `reconcile` again.

### 3. Local evidence is copied from the accepted record, and external blockers are dropped

`packages/aitm-core/src/aitm_core/housekeeping/basis.py`, `local_basis` (`retain`) and `_dependencies`.

`retain` stores the accepted Size, Estimate, ledger, retrospective, signoff, and Agent Cost as the observation. `LocalProjection.observe` returns that cache first, so those verifiers compare a value to itself. Signoff is invented as `(retro.by.session, "approved", ...)` whenever a retrospective exists, so a retrospective satisfies signoff. `_dependencies` always passes an empty external-blocker tuple, so `update-blocked` writes a set that omits them.

Counterexample: the story field Size is `S` and the accepted size is `M`. Local `verify-size` still passes. A dependent blocked by this story and by external issue 9 is rewritten to drop 9.

Fix: read those fields from the story record or the durable projection, not from the accepted map. Build signoff only from the bound signing request. Keep the external component in each dependency row and union it in `graph.blockers`.

### 4. Reopen runs a guard that is not selected and binds the previous cycle

`packages/aitm-core/src/aitm_core/housekeeping/routes.py`, `selected(..., reverse=True)` and `reopen`.

If the old manifest contains `update-blocked` and the reopen route does not, `selected` inserts `("onExit", BLOCKED)` and `reopen` evaluates it. That is a read and a possible write by a guard this route did not enable. The request also reuses `receipt.generation` and `receipt.delivery_digest or receipt.retro_digest` with outcome `reopened`, so incoming checks are not bound to the new cycle and tree.

Counterexample: Done `onEnter` has `update-blocked`, reopen exit and entry lists are empty, and the prior manifest recorded that guard. Reopen still observes and writes blocker rows. A new-cycle retrospective fails because the scope revision is still the previous delivery digest.

Fix: if a recorded blocker effect exists, apply the inverse projection in the route coordinator without resolving the guard. Skip that when the manifest has no such effect. Bind exit checks to the prior cycle and entry checks to the new generation, revision, and cycle.

### 5. Lost publication cannot be resumed

`packages/aitm-core/src/aitm_core/store/publication.py`, `Publisher` replay branch. `operations.py` `Journal.put` also treats `PublicationOutcome.PENDING` as `Hold`.

Any `housekeeping.record`, and any signoff payload that contains the bytes `"housekeeping":`, raises `ReplayConflict`. A committed prerequisite or close whose acknowledgement was lost cannot be published through the original operation.

Counterexample: the close commits locally, the manifest digest is in the payload, and the remote acknowledgement times out. Replay refuses the operation, so the story stays `pending` with no second transition allowed.

Fix: publish the already committed operation when its tree and parent are unchanged. Reconcile housekeeping only when the parent or intent differs. Do not treat a pending acknowledgement of a completed local commit as a failed prerequisite.

### 6. Child checks use the local projection file

`packages/aitm-core/src/aitm_core/housekeeping/routes.py`, `child_records`.

For Actual, coverage, disposition, Cost, links, and blockers, a missing `evidence/housekeeping/local/...` file becomes `None` or `[]`, then `Hold` if that differs from the manifest. Hosted children do not have that file. The check never reads the provider, and it never reports the failed child guard id when this drift path fires.

Counterexample: an epic child closed on the hosted adapter with Actual `1.5` in the manifest and on the board. `journal.read` returns `None`, the desired value is `1.5`, and the parent holds on `drifted actual` until someone writes a local file.

Fix: compare the manifest with a fresh observation from the child installation’s projection port. Keep the local file for local mode only.

### 7. The packaged workflow is not the qualified walk graph

`packages/aitm-core/src/aitm_core/setup/defaults.py`, `WORKFLOW`.

The file defines eight states and only three edges: plan to dev, review rework to dev, and review to done. Backlog, Design, Refine, and Ready for Plan have no outgoing edges, so a fresh install cannot follow the walk this default is supposed to pin.

Fix: generate these bytes from the qualified default graph and the delivery contract, then assert the loaded edge set, not only the Done `onEnter` list.

### 8. Dry run and replay do not judge retained evidence

`packages/aitm-core/src/aitm_core/housekeeping/operations.py`, `reconcile`: `preview` raises `Hold("live verification required")`, which is caught and returned as `unavailable`.

Explain, preview, dry run, and replay never compare retained inputs and never report a proposed delta. They only avoid I/O.

Counterexample: Actual is `None` and the retained timing supports `1.5`. `reconcile(..., preview=True)` returns unavailable and no proposal, so the operator cannot see the repair.

Fix: on every non-executing path, call `evaluate` with the retained observations, return the ordered proposals, and do not create a journal record or a claim.

### Also worth fixing with the above

- `housekeeping/rules.py`, merged-revision branch: an epic entry is not required to have a non-empty delivered revision, and nothing records provider merged state. `("repo", 42, "main", "")` passes. Require a revision or tree for every ledger row and compare a provider merged flag.
- `cli/phase_ports.py`, signoff branch: the new `ServicePorts` carries only `housekeeping` and `housekeeping_basis`, so the signoff phase loses the ports it previously received.
- `housekeeping/audit.py`: the audit compares only `issue-closed` and `board-terminal` with a boolean derived from the outcome. It does not compare native operation proof, so a post-commit receipt mismatch with both booleans already true reports clean.
