# Independent source SAR for #607

Grok 4.7 completed one read-only call after readiness. The full submitted packet was verified in the transcript.

CHANGES REQUIRED

The candidate does not meet the #45 / C38 acceptance contract. PR **#607** in `kburson/aitm`, story **#45**, target `codex/core-482-integration`. Base `2be6b7c82aa49a710e4f3c297636d87bd60d24eb`. Source head `223887513eb6c5b341bb04764cc623f6ad376168`. Synthetic merge `8ad4e8fdb9181ff910180086a01848f18f31478f`. Ordered parents `2be6b7c82aa49a710e4f3c297636d87bd60d24eb` `223887513eb6c5b341bb04764cc623f6ad376168`. Tree `01cd39fd397d90c763e361ef0e5f650a45e01463`. Hosted attempt-1 runs `46268292326` (repository) and `46268292324` (core) match that merge. Verifier `verified_at` `2026-11-29T13:42:41Z` is before readiness `2026-11-29T13:42:49Z`. Linux floors hold: core `1232/102/1334` (`10200 < 10672`) and usage `1644/142/1786` (`14200 < 14288`), one new core integration node and five core units over the #608 baseline `1227/101`.

`_reconcile` in `packages/aitm-core/src/aitm_core/reviews/activation.py` only treats an effective review as current when `fact.generation == view.attempt.generation`. Rank 15 keeps clock mode across `implementation-rebound`. After a pass is activated, a later rebound leaves `ReviewActivated.generation` on the old generation and the clock at `review-stopped`. The current-generation filter is then empty, and `state != "active"` returns "Verdict retained, pending eligible Review activation" without invalidating, without rewriting activation onto the new generation, and without re-checking source, capture, policy, or former holders. The clock stays stopped. That violates unchanged-source recovery, separate current activation authority, and source-change invalidation.

The same function’s already-effective staleness test treats a set `reviewed_generation` as license for any `input_manifest` drift:

`stale = old != source and (active.reviewed_generation is None or old != source.model_copy(update={"input_manifest": old.input_manifest}))`

Head and tree can stay fixed while the managed manifest changes, and the effective review remains effective. Same-generation qualification does compare full source and capture bytes. The recovered effective path does not.

Intake itself is clock-neutral and narrow. `qualified_review_intake` allows one capsule create plus one `core.review.recorded`, and both `services._stop_before_dispatch` and `store/backend.py` skip C31 only for `OperationCategory.REVIEW_INTAKE`. Activation still publishes `core.review.activated` and `core.attempt.clock.changed` in one append, and the CAS loop reloads on conflict. The installed `test_c38.py` node covers the current-holder refusal, missing bytes, findings, shared CAS retry, and overrun-before-activation. It does not cover retired-holder exclusion, unknown or incomplete lineage, exact-byte mismatch, stale proof, or rebound after stop. Those are the paths this leaf owns on top of #608.

REVIEW COMPLETE
