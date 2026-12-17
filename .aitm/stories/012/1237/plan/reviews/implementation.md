# #1237 · Implementation review decisions

[First review](grok-code-1.md) · [Corrections](https://github.com/kburson/aitm/commit/00173591cb53fa116304643f5d998515a63899ca) · [Aggregate request test](https://github.com/kburson/aitm/commit/cfa39f3a0bc334bab4ab518c792bd6b4998634c7)

1. **Uncertain sends.** A fresh successful comparison already skipped a resend, but left a stale claim. Record the confirming observation after restart. Serialize competing operations by target, including shared dependents. Hold unchanged uncertain sends. A prepared proposal with no send claim can resume.
2. **Traversal.** Interleave the state checks with the ordinary guard loop and defer them past preparation. An ordinary move cannot authorize Done. Signoff and disposal supply their own disposition. Missing evidence blocks outcome-dependent guards even in advisory mode.
3. **Local evidence.** Re-fold sizing from the pinned journal, check the signing request against the active binding and deterministic identity, retain explicit offline unknowns and preserve external blockers. A retrospective alone cannot provide approval.
4. **Reopen.** Separate outgoing checks from the proposed incoming stream and generation. Restore prior blocker projections through the coordinator without invoking a disabled capability. Keep restricted cross-story repairs separate.
5. **Publication.** Preserve the prohibition on automatic replay onto divergent history. Publisher.publish probes the shared operation first and uses the unchanged descendant directly. Only divergence calls _replay. Report the committed prerequisite ID on pending acknowledgment.
6. **Children.** Restrict the journal reader to local children and identify the failed check on drift. Hosted installations supply child proofs through their trusted basis and observe current fields through the provider. Overflow attribution requires independent child reads.
7. **Defaults.** WorkflowProfile.ordinary_edges generates adjacent state pairs, so the three explicit edges are overrides and rework. Assert the seven ordinary pairs and verify the installed walk.
8. **Preview.** Compare retained values with no live calls, claims or journal writes. Surface missing facts and proposed deltas without granting authority.
9. **Other observations.** Require explicit merged state and nonempty revision. Verify original operation and receipt in the explicit audit. The former signoff phase returned empty default ports. Preserve the narrow phase projection, including existing caller-supplied ports.

The added aggregate test captures an actual signoff transaction, supplies isolated admitted inventory and aggregate-child fakes, then reads and verifies the exact request digest for both profiles. It checks the frozen measurement endpoint, legacy endpoint, original event schema and missing-manifest rejection.

[Second review](grok-code-2.md) · [Historical proof correction](https://github.com/kburson/aitm/commit/d401b8261)

Grok verified the first-round dispositions against the full diff and surrounding source. Two additional corrections follow.

1. Replay and audit use the signed receipt to select historical proof. A legacy receipt remains valid without a manifest. A recorded digest requires immutable parent and current bytes, the original pinned workflow and policy, and the retained slot order. Loading the current workflow for the earlier decision could retroactively change it.
2. Reopen exits use the original outcome, generation, cycle, cutoff, revision and authenticated signer. The local reader rechecks the original retrospective digest. Entry gets the proposed stream, a new generation and revision, and the open outcome. The proposed graph still drives dependency reconciliation. Tests distinguish the two phases, check original approval and refuse missing original bytes.

[Third review](grok-code-3.md) · [Reversal ordering](https://github.com/kburson/aitm/commit/57b76f6b41da0e582dbc13d89fec5dd18ae1f12a)

Grok confirmed the historical proof and prior signing cycle fixes. The remaining counterexample combined an exit readback with implicit blocker reversal. The coordinator now retains the earlier graph and constructs the proposed projection separately, preserving unrelated and external blockers. It restores and confirms that projection before exit readback. With no readback, it restores once after the selected checks. Restricted sibling changes require separate reconciliation. The regression covers a conditional authorized write, restricted refusal, separate repair, and read-only confirmation.

[Fourth review · ACCEPT](grok-code-4.md)

Grok 4.7 accepted all changes since the third full review. No unresolved material finding remains for tree `615edc26a32de84ac86d946540dee956fab219ee`. The first three rounds reviewed the entire candidate each time. Round four reviewed the full delta from the third round. The workflow change keeps the existing pinned Core wheel job for compatible tests and runs the metrics and housekeeping tests with candidate Core, including the newly introduced imports. Accepted as a bounded compatibility split. The test evidence is independent of the reviewer verdict.
