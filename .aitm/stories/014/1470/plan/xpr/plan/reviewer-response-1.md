**REVISE** #1470 plan round 1. SHA256 `0d4924c01018db0b12b37db2964be8b2aece0f57355850b6a9b911eff47a3682`. Digest not recomputed.

The plan limits the write to `.aitm/stories/014/1458/story.md`, pins design `8d07dca84af5c4f38f7020831c554b4e82e0fd9ee89f3333b9b310c0534b1d69`, and keeps events, reviews, and plan bytes unchanged. Description repair stays separate from the missing target and preparation: no source transplant, no guessed target, no preparation write, no resumption, and no closure. It requires idempotence, stale-index rejection before repin, and `core.story.description-complete` blocked on the original bytes, then pass on the design’s exact statement and Scope. Placement waits on a later result review. This verdict covers the plan only.

F1. Replace “hold” with a decision matrix. On the corrected import with no source binding: `core.epic.children-ready` pass `child-readiness-inapplicable`; `core.plan.pickup-basis-current` blocked `accepted-plan-source-drifted`. A pickup-basis pass on that import fails the run. On the prior source-qualified copy only: both guards pass, and preparation remains `qualified-transition-preparation-unavailable` with no new preparation call. Record the unavailable facts: graduation has no plan key, section-30 identity supplies no delivery ref, and the parent has no accepted plan. Acceptance stays on that prior copy. The story stays in Plan.

Findings: F1.

1470