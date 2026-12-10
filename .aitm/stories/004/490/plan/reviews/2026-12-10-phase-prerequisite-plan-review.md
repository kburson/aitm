# Independent EP21 decomposition review

Grok 4.7 session `01a25f49-5e0a-7120-806f-ae1200bbb6b4`.

I'll review the EP21 decomposition amendment against the failed JIT, the accepted plan, and the C100/C101 stories, using only read-only file access.

**PASS**

The amendment correctly splits the failed #513 pickup. The missing qualified-port mount becomes one new direct #490 child, and C100/C101 keep their accepted product scope, estimates, and native prerequisites. Develop stays held until that child has its own JIT.

Digest (supplied, not recomputed with read/grep): `1e825e89c944f6c4ec725ecbb41e88643bddce14df0e789ce3107118f72df968`
Integration base: `13d7b4dcb1e04c3f6d3523d4d127c1fa63d1200e`
Failed JIT draft: `6014741673b0a1c20ff83cbfb4b0854731958fc710f710d017e214e295be5fd3`

The JIT failed because the #513 packet added production behavior on top of the accepted 4-hour `test_c100.py` walk: an optional hosted-phase capability on the selected managed runtime, a typed phase request, and port forwarding through `promote`/`demote`, `review changes`/`review pass`, `evidence reconcile`/`signoff`, and possibly the pre-push test path. The accepted plan says to split and rebalance before pickup when a child no longer fits four agent-hours, with four to six direct children per mini-epic.

The new leaf, **Supply qualified installed hosted phase ports** at 2.5 hours (0.5 + 0.75 + 0.75 + 0.5), is that split. It depends only on #242, targets `codex/490-integration`, and owns typed hosted-phase resolution through the committed enabled runtime plus forwarding into the existing lifecycle, review, verification, and authored closeout handlers C100 needs. It keeps C87/C89 operations, legacy routes, local authority, and fail-closed behavior, and it adds no production provider, MCP server, or alternate policy. The full Plan→Dev→Review→Dev→Review→Done walk stays on #513. No GitHub issue number is invented.

Composition stays inside the reviewed bounds. Children become five: #240, #242, the new phase child, #513, and #514. Recorded Refine estimates stay 4, 3.5, 4, and 4 hours. The epic record stays 15.5 hours; the forecast is 18 (15.5 + 2.5). The historical ledger is left unchanged. New edges are #242 → phase child → #513, and #514 must consume the new sibling receipt before merge. Epic trunk receipts stay the existing five (#15, #66, #81, #508, #512). C100’s native blockers (#242, #506, #507, #508, #509, #511) and C101’s (#81, #242, #499, #513) are retained.

C100 acceptance stays the installed walk, including lost draft, stale pre-push proof, pending/failed CI, retained review evidence, C102 rework, C99 same-target refresh, C41/C39 exact merge, and authored Done, at 4 hours. C101 acceptance stays CLI/MCP parity, refusal of direct managed effects, interrupted closeout replay, and trip demotion, pivot, and abandon refusals, with real host proof left to M2/M3, at 4 hours. The new child must pass its own JIT on the exact base before Develop, and #513 cannot enter Develop until that predecessor exists. No material findings.
