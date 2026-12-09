I'll re-check the three prior findings against the revised plan and the supplied handoff evidence only.

PASS

The three prior findings are closed in the revised plan, and the supplied handoff and frozen baselines do not show a remaining material gap.

1. Fresh qualification now has separate outcomes: unavailable for an absent receipt, activation, or immutable proof, or an unconfirmed publication; refusal for a contradictory, foreign, or mismatched authority, receipt, or literal target; the existing conflict result for compare-and-swap drift; and a distinct `local-delivery-result-advanced` hold when the literal target has moved past the receipt result before the first close, with no delivered disposition and no terminal batch. That matches the handoff’s unavailable / refused-or-conflict / dedicated-hold split.

2. Housekeeping is bound to the fixture operation: a prepare-free edge from Review into a nonterminal state whose onEnter is `core.delivery.verified`, then a direct empty-prepare edge whose operation is exactly `core.story.finalize-delivery`, with lookalike prepare rules and unrelated finalization operations rejected.

3. Installed acceptance now requires `deliver --method merge` to refuse on the still-unmerged literal target with no planning change, code change, or receipt, and only then the separate `git merge --no-ff` and one positive ordinary Git receipt plus one delivery event.
