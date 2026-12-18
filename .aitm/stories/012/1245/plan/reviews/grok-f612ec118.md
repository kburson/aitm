# #1245 · Grok 4.7 source review of f612ec118

Independent CLI review with grok-4.7-build. Session `01a28722-6cf8-7483-a204-b9953d8926f2`. Request SHA-256 `9de65479fb0eac2f4c4419744fecce53e66d003b626a9eb62a55688c3af31463`.

**REQUEST_CHANGES.** The diff leaves three adoption-correctness holes. Any one of them can misstate the migrated history or reject a valid legacy timestamp.

1. **A manual kind split replaces the story kind with `from` and drops `to`.** In `v0.py`, `_kind_history` sets `original` to `previous` whenever the first split is `manual-bootstrap`, `runtime_transition` is false, and `evidence` is a non-empty text list. The new test builds story 1 with header kind `epic` and a split `story → epic`, then expects `stories[0].kind.kind == "story"`. The explicit after-value and the header are discarded, so every such split is adopted as the pre-split kind. Keep the pre-split value as original provenance only, and adopt `to` when it agrees with the header. Block the story when they disagree.

2. **Whole-second offset conversion skips zero offsets.** In `apply.py`, `_timestamp` enters the new branch only when `parsed.utcoffset()` is truthy. `timedelta(0)` is falsy, so `+00:00` and `-00:00` never match, even though the regex allows them. `2026-12-08T00:26:47+00:00` falls through and does not become `2026-12-08T00:26:47Z`. Test `parsed.utcoffset() is not None` (and require `tzinfo` to be present). Add a `+00:00` case next to the existing `-06:00` case.

3. **The first-event rewind runs for every payload and hard-fails a terminal state with no `from`.** `initial_observation` treats `state` or `to` on `entries[0]` as a lifecycle observation. If that state is terminal, it requires a non-terminal `from`. With no events it uses `{"state": story.state}` and then calls `resolve(None)`. A header-only terminal story, which previously kept `story.state`, now raises. The same thing happens when the first record is a note or `core.children.added` whose terminal `state` is not a transition. Limit this rewind to a real state-transition event that carries `from`. Leave a terminal header with no events unchanged, and skip non-transition first events.
