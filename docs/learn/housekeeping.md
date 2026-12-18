# Completing a story with housekeeping checks

On a fresh install pass the review policy to `aitm init`. Omitting `--workflow` prepares the [packaged workflow](../../packages/aitm-core/src/aitm_core/setup/defaults.py). Commit the proposed files and rerun init as in the [CLI walk](core-cli-walk.md). The default uses local backlog storage even when sharing planning through a remote.

## Adopt selected checks

Existing installations keep the bytes selected by `.aitm.toml` under `workflow.file`. Compare your file with the packaged example. In the state named by `lifecycle.terminal`, keep the existing entry checks and insert the desired IDs. Preserve custom states, edges, actions and exit lists. For example, the default has this terminal state and retains `core.closeout.complete` on Review exit.

```toml
[[states]]
id = "done"
label = "Done"
onEnter = [
  "core.closeout.terminal-disposition-valid",
  "core.closeout.verify-merged-revision",
  "core.closeout.update-linked-pr",
  "core.closeout.verify-size",
  "core.closeout.verify-estimate",
  "core.closeout.update-actual",
  "core.closeout.update-actual-coverage",
  "core.closeout.update-disposition",
  "core.closeout.verify-agent-cost",
  "core.closeout.update-cost",
  "core.closeout.update-blocked",
  "core.closeout.verify-retrospective",
  "core.closeout.verify-signoff",
  "core.closeout.verify-child-housekeeping",
  "core.closeout.verify-readback",
]
action = ["core.backlog.project"]
onExit = []
```

For earlier sizing, append the two sizing IDs to Plan's existing `onExit`. Keep them at Done to check again. Use a state entry or exit list only. Each slot accepts an ID once. Validate every route including disposal before committing and activating the policy through normal workflow reconciliation. Place readback after the last update on that traversal. Removing it retains each update's confirmation. Readback by itself checks the trusted comparison scope. A required input that is unavailable at a chosen state will hold that transition, even in advisory mode.

## Manual checklist and repairs

1. Match the delivery ledger to merged repository, target branch and delivered revision for this cycle. Record explicit authorization for PR-free work.
2. Check native issue and project PR links. Text links do not count. At a verified cap, retain the complete ledger and verify every overflow PR against its child. Fix missing child links separately.
3. Match Size against the profile and accepted sizing.
4. Check Estimate value, units, scope, basis and current revision. Retain earlier estimates.
5. Recompute Actual from eligible delivery windows through proof acceptance. Union overlaps, subtract pauses and round hours once to four decimals. Never copy batch hours to children.
6. Check provenance independently. Reconstructed values need explicit Partial authorization, gap reasons and training exclusion.
7. Verify the approved [Project 24 mapping](project24.md). Delivered requires a verified merge to the parent epic origin branch or the default branch. Only default-branch integration is release-ready.
8. Compare the Agent Cost table to scoped receipts by actor. Check cached input, new input, output, price basis, cutoff and explicit unknowns.
9. Compare Cost using one approved series, currency and precision. Allocate shared receipts once. Leave authorized unknown amounts blank.
10. Recompute Blocked-By for the subject and affected dependents, including confirmed empty sets. Preserve other blockers and declarations. Recheck on reopen.
11. Author a dated retrospective for this cycle. Include the outcome, evidence, gaps and lessons.
12. Check current signatures, approval, scope and revision. The current signing session must match the bound author.
13. For epics, inspect every required child's current terminal proof and applicable checks. Repair that child's failed requirement separately.
14. Read every configured value and native relationship again. Retain the receipt. Verify native closure, issue state and project status together after publication.

For an offline story the retrospective format is illustrated below. Cycle is the first native event sequence of this cycle. Use the actual evidence and date. The optional final declaration records unavailable offline usage explicitly and excludes that cost from training. It cannot substitute for hosted receipts.

```markdown
# Delivery
Date: 2026-12-17
Cycle: 1
Outcome: delivered
Evidence: local delivery receipt and approved source review
Gaps: offline usage was unavailable
Lessons: retain provider receipts before starting the next cycle
Usage: unknown (exclude from training)
```

## If closure stops

Inspect the failed ID, field, expected and observed values. Restore unavailable provider access or repair the authoritative evidence. Retry the same request after reading the current target. A claimed send with unknown status requires reconciliation. Never resend blindly. A partial projection cannot authorize dependent work. The store retains claims and confirmations in the story's `evidence/housekeeping/` directory. A sealed manifest becomes effective with the corresponding committed transition. Recover a pending publication through its original operation.

Use `aitm explain 123 --anchor "$anchor" --installation "$installation" --audit-housekeeping` to compare status with the native journal. External audit requires an installed read-only provider. An external auto-close can precede authority. Investigate that mismatch before accepting completion. For bootstrap records without native proof, inspect the board manually. For example, #1199 needed three missing fields checked on thirteen items, ten epic links plus two overflow receipts, and an explicitly reconstructed 105549 seconds (29.3192 hours, Partial, excluded). Never create a synthetic native close.

## Provider scope and extension

The trusted host supplies accepted input records and a scoped observation port. The controlled GitHub adapter requires complete paginated reads and conditional changes. Missing conditional support requires manual repair and readback. This feature enables no live GitHub writes or historical backfill.

To add a future read-only check such as `verify-release-note`, register `Check("verify-release-note")` in the library, implement the `release-note` expectation in `housekeeping/rules.py` and supply the typed evidence and observation through the host. Test alone, absent, stale and unavailable before selecting it in a profile. Leave the dispatcher unchanged.

## Running AITM on this repository

The committed root file `aitm.user.toml` replaces `aitm.default.toml` in full. Commit its removal to use the example. Only repositories without either file use `.aitm.toml`. Verify the selected path and digest on the admitted code tree. Fix malformed or nonregular entries at that path. Uncommitted changes have no effect. Both AITM policies select `aitm-workflow.toml` with all fourteen checks and the same inline review policy.

These files do not authorize migration or a writer. Use the manual checklist for #1243 through #1249. Keep the approved migration declaration and scope tied to frozen inputs. Never reuse a declaration after the tip changes. Require an authenticated session, verified handoff and operation-specific evidence for native work.

Before signoff use non-closing PR references. Check that the issue stayed open through merge and establish native linkage. Hold unexpected closure. Verify terminal status and issue readback through the coordinator before sealing. The queued terminal action audits the published operation. Recover missing acknowledgements by operation ID and re-read before considering a repair.

Use `aitm explain STORY --audit-housekeeping --anchor ANCHOR` for a read-only comparison. Preview a warning with `aitm reconcile-housekeeping STORY --decision ID --anchor ANCHOR`. Add `--choice defer` to retain a discrepancy. During freeze only external deferral is available. When permitted, `restore` updates GitHub from verified planning and `adopt` revises editable planning inputs from GitHub. Unsupported writes require authorized manual repair followed by fresh readback. A GitHub edit cannot supply proof of completion.
