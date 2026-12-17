# #1237 · Independent implementation review 2

[PR #1242](https://github.com/kburson/aitm/pull/1242) · [Candidate](https://github.com/kburson/aitm/commit/00173591cb53fa116304643f5d998515a63899ca) · [Disposition](implementation.md)

Grok CLI requested `grok-4.7` and reported `grok-4.7-build`. Read-only whole-branch review against `34bfe4994817853fdcf930a6446b506b505dee48` with the story, accepted specification and plan. No agent delegation, shell or web tools. Only the final response and review metadata are retained here.

- Tree `7db354ca2ac34d300157790cdd02e5d2814894a7`
- Session `01a28651-e12e-76f0-b2d7-0f575a5b2656`, request `9699a4a3-6ec9-43ea-89b6-f733ac63a6ba`, stop `end_turn`
- Cached input 515,456, new input 104,698, output 28,495, reported USD 0.21695196. Billing unknown.

## SHA-256

- candidate.diff `2b17c97a87bcc21c5d0d003526895207dec8e0a401daf4b276e3bce80127f398`
- request `630291136d18b96694b201bc41545b76d102bd3251c122b7c70621ac51783d42`
- context.txt `d61e54c7eb80283ee1260d664dae645a807be4b1888b8882f9d45c3a92e684c5`
- previous.txt `d0ee110b8d7045f61fc6311f0a12b531303f4d21a53e29ea1bdf662f773be43f`

## Reviewer response

I'll review the full candidate diff against the story and the prior review, starting with the omitted sections and the supplied context.

The diff ends at `END-1237-DIFF`. I'll read the prior review and the supplied context next, then recheck each claimed fix.

## REQUEST_CHANGES

Scope reviewed: the full candidate diff from `34bfe4994817853fdcf930a6446b506b505dee48` to `7db354ca2ac34d300157790cdd02e5d2814894a7`, including the workflow, docs, Core housekeeping, machine, signoff, delivery, recovery, setup, publication, phase ports, and the GitHub adapter, through `END-1237-DIFF`. Tests were not executed. Profile, publisher, and phase-port behavior were checked against the supplied context.

Prior findings on crash adoption, prepare-time double execution, local self-comparison, unselected reopen guards, fast-forward publication, local-only child files, synthesized `ordinary_edges`, retained preview, empty signoff ports, and native audit proof are not reproduced under the stated clarifications.

### 1. Historical closes are judged against the live profile

`packages/aitm-core/src/aitm_core/housekeeping/routes.py:305` (`check_selection`), called from `signoff.py` `_replay` and `cli/explanation.py` `audit_installed`.

`bool(expected) != bool(receipt.housekeeping)` uses the workflow loaded now. A close that committed with no housekeeping digest fails once Done gains these IDs. A close that recorded a manifest fails after those IDs are removed. Legacy proof is supposed to stay valid when the original traversal did not select these checks.

Counterexample: a story closed before adoption has `receipt.housekeeping is None` and a valid terminal operation. The owner inserts the fourteen IDs into Done `onEnter`. `aitm explain --audit-housekeeping`, and signoff replay, raise `missing or unexpected housekeeping receipt` even though the committed receipt and operation are unchanged.

Fix: for an already committed receipt, follow the recorded digest. Absent means the legacy path. Present means verify that manifest and its stored slots. Do not require the current profile’s selection to match.

### 2. Reopen exit checks are bound to `reopened`, not the prior cycle

`packages/aitm-core/src/aitm_core/housekeeping/routes.py:528` (`reopen`, the `prior` request).

Generation, revision, and raw bytes are split, and blocker reversal no longer inserts `update-blocked`. Both phases still use `outcome="reopened"`. The entry request copies that outcome. Outgoing retrospective, signoff, and disposition checks therefore see the reopen intent rather than the closed cycle. The manifest’s prior outcome is ignored. Reversal already has a separate open-graph path.

Counterexample: Done `onExit` contains `core.closeout.verify-retrospective`. The closed cycle’s retro says `Outcome: delivered`. Reopen builds the exit scope with outcome `reopened`, the guard requires those to match, and reopen stops. The same exit with `verify-signoff` has no prior approval bound, so it is unavailable instead of checking the closing signer.

Fix: bind exit scope outcome, cycle, and revision from the retained manifest. Bind entry to the new cycle and open outcome. Keep `reverse_dependencies` as the only open-graph write, still without dispatching an unselected guard.
