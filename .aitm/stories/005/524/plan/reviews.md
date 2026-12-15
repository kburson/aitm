## hostplan

Claude Sonnet 5.5 input SHA256 fe9c8cd328899afe6d7c38ad0add13262c0e509c237d8ad600b317265be22067

[21:52:03]
**Overall: FAIL.** The sizing holds: the units sum to 40.75 h, or 44.5 h with #525, and each unit is at most 4 h. The decomposition still has cross-cutting omissions and several units lack a testable gate.

## Cross-cutting blockers
1. **No dependency order.** H4 (identities) must come before H1, H3, H5 and H6. H6 must come before H7–H10. H1 publication must come before H3. State these as native blockers.
2. **No live-versus-fake matrix.** H8 says "no live governed writes". H6 and H10 still create PRs and delete branches. H11 needs live sandbox merge evidence. Say which actor performs each sandbox write, such as a test harness or owner-manual action. Say which effects are fake-only. Without this, H11 cannot produce hosted evidence without breaking the #1176 split.
3. **No disposable-scope allowlist.** Every mutating unit must refuse any repository or Project that isn't the pinned disposable one. That includes kburson/aitm, kburson/ai-task-manager and production Projects. Right now only H5 limits scope.
4. **No credential and redaction gate.** Read and mutation credentials must be separate. Receipts must never contain token values.
5. **No rate-limit rule for writes.** Secondary-limit 403 or 429 responses must be treated as uncertain, with Retry-After honored and no blind replay. Only #525 has this.
6. **Unowned `GitHostProvider` methods.** `fetch_candidate`, `file_url`, `commit_url`, `default_branch` and `observe_review` have no owner.
7. **No fake-parity check.** Recorded fixtures must be reconciled against the H11 sandbox results.
8. **Per-unit gate not defined.** Each unit needs:
   - an exact-tree check;
   - an installed-wheel test;
   - an out-of-scope refusal test;
   - an unsupported-means-refuse test, never a silent downgrade;
   - a no-secret-leak test;
   - a check that the #525 handoff has not drifted.

## Per story
- **H1 FAIL.**
  - Define when the provider may emit `absent-with-proof`. GitHub search is eventually consistent, so absence needs an exhaustive bounded scan, otherwise the result stays `uncertain` and goes to manual.
  - The correlation marker can be forged. Bind it to the repository ID and the authenticated actor, not to body text alone.
  - Refuse PR entries, because PRs share the issue number space.
  - Cover `observe_issue`, `issue_url` and the issuer-mismatch rule.
- **H2 PASS.** Return `unsupported` when the sub-issue or dependency APIs are unavailable. Never emulate them with body text. Bind edge actions to Core `ActionKey`.
- **H3 FAIL.**
  - Add the #181 C05 timing and Cost dependencies from acceptance item 4.
  - Make the field-ownership and manual-edit decision record a gate.
  - Explicitly refuse the every-push audit trigger.
  - GitHub has no atomic compare-and-set on Project fields. Document the check-then-write race and detect it by readback.
  - 3.75 h is tight for this scope.
- **H4 FAIL.**
  - A user-owned Projects v2 board likely needs a classic PAT with `project` scope. Fine-grained PATs and GitHub Apps may not reach it. Verify this feasibility first.
  - Pin node IDs and detect rename or transfer drift.
  - Say whether H4 may create the Project or only discover it.
- **H5 FAIL.**
  - Private repositories on a free plan may not support branch protection or rulesets. The expected outcome there is `manual` or `unsupported`.
  - Forbid `applied` and `already-protected` outside the disposable repository.
  - Map every `ProtectionRules` field to the effective rules, including ruleset layering, and test the readback.
- **H6 PASS.** Add lost-reply recovery for PR create by exact head and base query. Add refusal of a head repository that doesn't match.
- **H7 FAIL.**
  - Bind required checks to app ID and workflow identity, not name. Define the outcome for neutral, skipped, cancelled and action_required checks.
  - `pull_request` workflows test the merge ref, not the head tree. Define "tested tree" accordingly.
  - Assign `observe_review`.
- **H8 FAIL.**
  - The broker contract (M3, still a draft) is undefined. Test that the provider returns `unsupported` without attestation and never falls back to a direct token write.
  - Require an exact refspec, no force push and a lease.
  - Fakes need the parity check above.
- **H9 FAIL.**
  - Say whether H9 observes merges only or also executes them. Execution is a governed write and is deferred to #1176.
  - Merge queue, squash and rebase produce new commits. Define parent and tree expectations for each, or mark them unsupported.
- **H10 FAIL.**
  - Deletion and close are destructive. Restrict them to resources provably created by this attempt and incarnation.
  - Refuse the default and protected branches.
  - Test that a hold leaves everything unchanged.
- **H11 FAIL.**
  - Add the live-versus-fake matrix.
  - Requires proof that the #525 receipt is still valid in the second wheel.
  - Doctor must show installed, enabled and live-qualified separately, with governed PR writes shown as not live-qualified and deferred to #1176.
  - Epic-closure criteria must record the #1176 and M3 deferrals.
  - 3.5 h is likely too small for a first full live exercise. A live defect should reopen its owning child, not be patched in H11.

Cached input 0 new input 23072 output 6823

## hostplan2

Claude Sonnet 5.5 input SHA256 0c7c9d1732f1c84dbf3b7f8470a1bef7dd925665593defbe57b19863e1745764

[21:54:16]
**Overall: FAIL.** There are four fixable blockers, listed below. Sequence and scope pass. Acceptance fails.

**Assessment**
- **Sequence: PASS.** The order is acyclic and consistent: H4, then H1/H5/H6, then H2/H3 (after H1), H7, H8, H9, H10, and finally H11. Nothing depends on #1176.
- **Scope: PASS.** The estimates sum to 44.5 h (17.75 + 19.5 + 3.5 + 3.75 for #525). Every child is at most 4 h. Governed writes stay simulated, and the synthetic exercise is explicitly not an activation. The #1176 and M3 deferral is stated.
- **Acceptance: FAIL.** The blockers are below.

**Cross-cutting blockers**
1. **403 handling:** The gate says "On 403/429 ... return pending." A 403 can be a permission denial or a secondary rate limit. Pending-with-retry should apply only when the response carries Retry-After or rate-limit headers. A plain 403 must be an authorization refusal. Otherwise H4's "actionable missing permission" cases contradict the gate, and #525's authorization-failure refusal does too.
2. **"No automatic write retry" vs recovery:** State that recovery by exact readback is not a retry. Otherwise H1, H6 and H8 can be read as contradicting that rule.

**Per story**
- **H1: PASS.** Add a terminal state for an unknown outcome that readback can never resolve. That state should be a manual-reconcile disposition, not indefinite pending.
- **H2: PASS.** Add a capability probe so that sub-issue and dependency APIs missing on the private plan return "unsupported."
- **H3: FAIL.** The scope is too large for 3.75 h and likely exceeds the 4 h cap. It includes:
  - field mapping
  - owner and version checks before and after writes
  - conflict handling
  - half-even rounding
  - the pending, partial and unavailable cases
  - lost reply
  - supersession

  Split it, for example mapping and readback versus conflict, lost-reply and supersession. Or re-estimate with an explicit cut line.
- **H4: PASS.** Name who performs the Project write probe (the coordinator) and what artifact proves it.
- **H5: PASS.**
- **H6: PASS.** Say which readbacks are live (coordinator-created PRs) and which are simulated. Draft creation itself is a governed write.
- **H7: FAIL.** "Checks on the pinned tested merge tree" is not observable through the Checks API. The `refs/pull/N/merge` ref is mutable. Specify a fixture workflow that emits the tested tree and merge SHA as attested output. Also specify how those values are bound to the check run's app, workflow and head SHA. Without that, the tree claim can't be proved.
- **H8: PASS.** It is at the 4 h cap, so keep the four operations to fakes only.
- **H9: PASS.** Keep the #158 refusal as the default-target boundary.
- **H10: PASS.**
- **H11: FAIL.** 3.5 h cannot cover all of the following:
  - the second wheel
  - the Core-only and selective-enablement checks
  - live fixture-versus-readback comparison
  - evidence capture
  - archive
  - independent aggregate review
  - merge-tree verification
  - CI recheck
  - closing the children and the epic

  Split it into verification and closure. Require the sanitized evidence to be retained and verified before the repository is archived. Closing epic #524 must record that M3 and #1176 are deferred.

**To flip to PASS:** fix 403 semantics, resize H3 and H11, and define H7's tested-tree attestation.

Cached input 0 new input 33690 output 4804

## hostplan3

Claude Sonnet 5.5 input SHA256 b4f773dbb933dbc768bb5a3dbfcd3c862bca48fd3beac4bdf0126172292bdf4e

[21:55:15]
**Overall: PASS.** I found no material plan blockers.

**Checks**
- **Estimates:** The units sum to 40.75 h. With #525's 3.75 h that is 44.5 h. Adding H3b (3.25 h) and H12 (3 h) gives 50.75 h. Every child is 4 h or less.
- **Dependency order:** There are no cycles. The order is H4, then H1, H5 and H6. H2 and H3 need H1. H3b needs H3 and #230. H7 needs H6. H8 needs H6 and H7. H9 needs H8 and H5. H10 needs H9. H11 joins H2, H3b, H5 and H10. H12 follows H11. #1176 is not a dependency.
- **Authority:** #525 stays unchanged and anonymous. Authenticated effects are limited to the disposable repository and Project. H6–H10 governed writes are simulated or refused, with no token fallback and no production claims. Unsupported authority is refused, not downgraded.

**Per story**
- **H4: PASS.** The creation receipt proves Project write access and gates everything else.
- **H1: PASS.** The plan reconciles unknown responses by exact read-only checks, then manual resolution. It never makes a second write or infers absence from search.
- **H2: PASS.** It probes both APIs, and unsupported cases stay unsupported.
- **H3: PASS.** It covers sparse Status, ownership, the manual trigger, conflict handling, readback and lost-reply recovery. It states the missing-CAS race and does not qualify for production.
- **H3b: PASS.** It owns #181 C05 Actual and Cost and the staged coverage mapping. It is gated on H3 and #230.
- **H5: PASS.** It falls back to manual disposition when plans, layering or readback are insufficient, and never reports a false applied status.
- **H6: PASS.** Draft creation is a fake broker translation. Live reads touch only the coordinator-created draft.
- **H7: PASS.** The pinned workflow evidence is explicitly fixture evidence, not an attestation. Absent proof means unavailable, and the tested tree is never inferred from the moving merge ref.
- **H8: PASS.** It uses fakes with no live writes.
- **H9: PASS.** It accepts only two-parent merges. Queue, squash, rebase and unsupported fences are refused.
- **H10: PASS.** It retires only owned, exact, unprotected, non-default resources.
- **H11: PASS.** It compares fixtures against real readbacks and reopens the responsible unit on mismatch.
- **H12: PASS.** It owns hashed evidence retention before archive, archive readback, independent review and the #1176 deferral.

**Non-blocking cleanups (fix when the plan is written up)**
- The gate matrix still has H3 carrying the Actual, Cost and coverage verification and H11 as the aggregate owner. Reassign those to H3b and H12 so ownership is unambiguous.
- The H11 line still says "archive disposable resources". Move that to H12 as the later ruling states.
- Make the H3b "four-place half-even, complete-only Cost" tests explicit in H3b's acceptance list.

Cached input 21307 new input 12997 output 2663

