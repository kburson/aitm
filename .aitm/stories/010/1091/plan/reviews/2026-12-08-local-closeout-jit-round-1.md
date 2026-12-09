I'll review the supplied #1091 packet only, against the exact local-close contract, narrow authority, compatibility, and acceptance scope.

FAIL

The plan joins the frozen #1090 reader, the C39 receipt, and the C42/C103 gates, and it keeps direct Review→Done, Spike, and existing wire shapes on their current paths. It is not yet a precise, narrow, testable close contract.

1. Fresh local qualification has no outcome contract. The handoff requires absent proof to stay unavailable, contradiction or drift to follow the owning adapter as refused or conflict, and a literal target that has moved past the receipt’s observed result before the first close to use a dedicated hold. The plan only says a local qualification failure withholds delivered status and lists “wrong literal target” among mismatches. One generic fence reason would satisfy that text, including the live tip-versus-receipt-result check.

2. Housekeeping authority is not registered to the fixture’s operation. The supplied Review→Housekeeping profiles admit only a nonterminal successor whose onEnter is `core.delivery.verified`, with no prepare, and a direct `core.story.finalize-delivery` edge to terminal. The plan derives the phase from “a configured C42 finalization edge” and “installed authored sign-off” without binding that operation id or an empty prepare set. A lookalike terminal edge can qualify.

3. Installed acceptance does not require the observed pre-merge refusal. The frozen runs show `deliver --method merge` refusing before the separate `git merge --no-ff`, then appending one receipt only for the literal result. The acceptance paragraph starts at independent review, the merge, and a positive receipt. A post-merge receipt alone would pass it.
