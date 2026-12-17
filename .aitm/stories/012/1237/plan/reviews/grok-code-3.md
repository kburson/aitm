# #1237 · Independent implementation review 3

[PR #1242](https://github.com/kburson/aitm/pull/1242) · [Candidate](https://github.com/kburson/aitm/commit/d401b8261842333b0a93ced6784e15899ce8a0fd) · [Disposition](implementation.md)

Grok CLI requested `grok-4.7` and reported `grok-4.7-build`. Read-only whole-branch review against `34bfe4994817853fdcf930a6446b506b505dee48` with the story, accepted specification and plan. No agent delegation, shell or web tools. Only the final response and review metadata are retained here.

- Tree `e13519da146e1d1b45f74716c6c7a793ca65e638`
- Session `01a2865a-04ee-71c0-ad53-5f1274d3ba4c`, request `c042dedc-9607-435f-815a-87ee1bd28e0f`, stop `end_turn`
- Cached input 1,646,080, new input 267,599, output 56,432, reported USD 0.5769222. Billing unknown.

## SHA-256

- candidate.diff `edf17882f279b09322832134b801ea461a36955c182638d693d82bb867d2837b`
- request `d82d779ae7e0fb357eb49a9e314a855f56e0e0098ee9f63c3cb8520294a2677b`
- context.txt `b44dcd6856a7ecedb09672fb7b775df6c794a0c4d8687b0e84be74e99a0e7ab8`
- previous.txt `c7b03b27075f3bdcbeab51dcaf6c55e17cc715b9a0ee98c21a226650c6d6ead0`
- changes.diff `3dd218ecadaba58d39276301e8f641a5303e15fd2614407e0a8a05855268182d`

## Reviewer response

I'll review the candidate against the design and the prior findings, starting with the review procedure and the sections that were not in the excerpt.

## REQUEST_CHANGES

Scope reviewed: the full candidate diff from `34bfe4994817853fdcf930a6446b506b505dee48` to `e13519da146e1d1b45f74716c6c7a793ca65e638`, through `END-1237-DIFF`, plus `previous.txt` and `changes.diff`. Profile `ordinary_edges`, publisher replay, and signoff phase ports were checked in the supplied context. Tests were not executed.

Historical proof is resolved. Replay and audit call `retained`, which returns immediately when `receipt.housekeeping` is absent and otherwise checks the stored manifest, including its own slots. The live profile is not consulted.

The signed-cycle split is resolved for outcome, retro, and signer. The exit request uses the stored outcome, the prior receipt, and `prior_scope`. The entry request uses `reopened`, drops that receipt, and `reopen` rejects an entry cycle equal to the stored cycle. `reverse_dependencies` is still a separate write.

### 1. Exit readback expects the open blocker graph before reversal runs

`packages/aitm-core/src/aitm_core/housekeeping/basis.py:338` and `packages/aitm-core/src/aitm_core/housekeeping/routes.py:570`

Any exit basis with `request.previous` builds dependency rows as `"reopened"`. The default readback scope includes `blocked` (`basis.py:329`). `verify-readback` has no write target, so a mismatch is terminal (`rules.py:186`). `reopen` runs the whole exit slot at `routes.py:570` and only then calls `reverse_dependencies` at `routes.py:576`. A blocked exit raises `_refused` first, so the recorded projection is never restored.

Counterexample: story 1 blocks story 2, and Done `onExit` is only `core.closeout.verify-readback`. The stored projection for story 2 does not include 1. Reopen builds an open-graph expectation that does include 1. Readback compares that with the still-closed value, returns blocked, and reversal never runs. The same hold occurs when the close manifest recorded `update-blocked` and the reopen traversal does not select it.

Fix: give exit guards the prior-cycle dependency rows (`scope.outcome`). Build the open graph only inside `reverse_dependencies`. Run that reversal before exit `verify-readback`, then read back the reversed `blocked` values. Entry checks stay on the new cycle.
