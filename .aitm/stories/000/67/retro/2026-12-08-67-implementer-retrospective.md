# AITM #67 implementation retrospective

Signed by Codex as delivery coordinator at `2026-12-09T22:11:16Z`.

**Delivered.** PR #1117 landed at `03be64d80a258f396b798618508cdfb6da4d4902` with exact reviewed tree `5e978dad53d9efc7d1cfb2c82dbf6678b973b025`.

The qualification module exercised three installed recovery scenarios on a locked non-editable package. Independent Git readback verified code and planning trees, journal checksums and operation identities.

Local author and coordination usage and billed cost are unknown. Reviewer units are retained where reported.

# C68 authored recovery component

I prepared `/tmp/aitm-487-delivery/67-authored-component.py` for the `test_authored_sync_and_late_activation` qualification. This component uses the native #65 default fixture twice. The first fixture keeps the genuine accepted Plan and JIT before Promote, validates the distinct successful authored sync and stale outer Promote, and checks both saved conflict bodies against their original bytes and digests after a distinct Git author advances planning. The second fixture observes the #65 managed verifier, exact independent approval, Review entry, causal activation and clock-stop pair, and fresh no-op reconciliation replay through the installed CLI. The component retains nine checkpoints with runtime code and planning coordinates, operation IDs, journal digests and the checked observations.

The package environment resolves `aitm_core` from the locked wheel's `site-packages`, with `editable=false`. Archived and approved code have tree `dde718fd743b8431ddb28d04f4f61661671ca51e`. The disposable test uses a stub only for report checkpoint capture. All authoring and reconciliation use real installed producers. The peer-author fixture modifies only its private planning repo.

- Component SHA-256 `577527612a84659a170043e17ea47f6cdce2b4f4df5aa18b1ec362fd1942f1da`
- External focused RED `67-authored-red.log` records the expected missing-component assertion.
- Native authored sync and conflict checks reached the fresh Review fixture. The first run exposed the execution baseline versus candidate distinction, and the late continuation exposed the separate review-intake and CLI reconciliation identities. The component now reads strict journal payloads as JSON and compares the exact managed candidate and capsule.
- The resumed locked witness passed after checking the retained managed receipt against the typed execution candidate. `67-authored-resume-corrected.log` records the active clock at early approval and Review entry, one shared activation and clock-stop operation, and zero replay rows with `verified-delivery-required`. This resumed witness reused the saved disposable checkpoint.
- Independent readback of the native authored fixture matched the untouched working Plan and committed peer Plan to both exported bodies and to receipt digests `f618510f064244628132d23f793bd0752890b6b78a29557cf9de918aaa391000` (local) and `78e2f23a55217573efa6d7f4aecaeefdfe29254ad1dd8c064ebde81198b791a1` (peer). Peer tip `792d6da8c54b677e28c32cb8da22522e07ff06a8` has author `planning-peer@example.invalid`. The journal was byte-identical across the two new planning commits.
- Fresh corrected end-to-end verification passed on the locked non-editable wheel with `1 passed in 342.30s`. `67-authored-verified.log` records pytest. `67-authored-verified-disposables/test_authored_sync_and_late_ac0/authored-report.json` retains all nine checkpoints. Independent readback verified the identical journal across all three authored checkpoints and identical planning commit/tree/journal across activation and replay.

Signed by Codex `/root/c68_authored` on 2026-12-09.

# C68 provisional adoption and Dev Explain component

I prepared `/tmp/aitm-487-delivery/67-provisional-component.py` for `test_provisional_attempt`. The component invokes the delivered #1102/#1103 witness for unseeded advisory Plan acceptance, existing-branch custody and same-attempt C16/C27 reconciliation. A direct Git readback folds each committed journal and checks the unchanged original start and one active clock row, the allowance and used time, the pending unbound attempt, and the reconciled holder, exact source and one current implementing participant. It verifies both native CLI replay identities, the separate committed reservation operation and the unrelated sync and test-prepare refusals.

The separate #1104 fixture makes the real advisory Plan-to-Dev promotion and reads the current Dev state through installed Explain from a linked worktree with substituted directive bytes. The component checks the typed edge, guard, eligible Promote command and required inputs. It compares the single available directive with the committed source bytes and SHA-256 and checks planning and code refs, journal, worktree bytes and absence of effect dispatch after the read.

The non-editable Core package resolves from the frozen environment's site-packages. Its archived tree equals `dde718fd743b8431ddb28d04f4f61661671ca51e`, the tree at approved base `c836940c59729a8e43503e3c6831ddbdc2296fc0`.

- Component SHA-256 `294e52e1bf6bc646729f991c4fa3980f8c9d5869c2b3a2cc13e08462c24f7e3c`.
- Delivered producer tests passed in 74.10 seconds. [Transcript](/tmp/aitm-487-delivery/67-provisional-producer.GuVcde/results.log)
- Independent native Git readback authenticated the adoption proof and the Dev Explain read separately. [Adoption proof](/tmp/aitm-487-delivery/67-provisional-component.t9MQzN/disposables-final/test_provisional_component0/adoption/adoption-proof.json) · [Dev readback](/tmp/aitm-487-delivery/67-provisional-component.t9MQzN/dev-cold-readback.log)
- The complete standalone component passed in 107.16 seconds. [Transcript](/tmp/aitm-487-delivery/67-provisional-component.t9MQzN/verified.log) · [Final Dev proof](/tmp/aitm-487-delivery/67-provisional-component.t9MQzN/disposables-verified/test_provisional_component0/directive/dev-explain-proof.json)
- Ruff lint and formatting passed with a temporary checkpoint stub. All command effects used installed producers.

Signed by Codex `/root/c68_provisional` on 2026-12-09.

# AITM #67 evidence-only rerun component

The component reuses the delivered C61 local rerun to record the original unverified close, evidence binding and read-only Explain, managed verification and late activation, verified delivery, and a delivered sign-off with cold replay. It uses the C61 profile with its empty Review action. The independently verified producer shared-stopped control is recorded in `57-c61-checked-shared.log`.

The isolated full native rerun completed on the locked non-editable Core wheel with one passing test in 602.83 seconds. Its five checkpoint commits, trees, journal digests and operation IDs are in `67-rerun-scratch/first.log`. The delivered close and fresh replay both returned `closeout-c52b60f63f4b194c2517158bdf27a6d104c2bb8f402a257cba0b6bc01899eedc`.

The initial typed parser failed because the decoded JSON arrays reached strict tuple fields through Python validation. The component now validates the native command JSON in JSON mode. A fresh installed Explain on the pending holder passed with that parser and preserved planning commit, tree, exact journal bytes and both code refs. Full read result in `67-rerun-scratch/typed-read.log`. The signed note records the isolated producer verification and focused parser retest. The assembled candidate run covers the latest report fields.

Signed by Codex, C68 rerun component implementer, 2026-12-09.
