# #1237 · Review decisions

The [initial design review](grok-d1.md) requested changes. The [joint review](../../plan/reviews/grok-both1.md) accepted that same design and requested plan changes. Both reviewed the [first draft](https://github.com/kburson/aitm/tree/839b9dee4f7f30c4a8608774d13b712ef45a46d1/.aitm/stories/012/1237). We addressed both sets before resubmission.

| Findings | Resolution |
|---|---|
| Design 1, joint 2 and 8 | Resolve defaults only on new allocation, before strict validation. Requiring an operator-supplied file would leave fresh installations without a default. Task 6 pins exact terminal and exit lists and tests custom bytes. |
| Design 2–3 and 7, joint 1 and 3 | Reject edge IDs by location, scan full traversals and check actual capability availability. Tasks 1 and 5 separate removal from unavailable registration. |
| Design 4–5, joint 4 | Task 5 seals a prerequisite manifest, preserves exact close records and reuses a frozen pre-terminal cutoff for report reconstruction. |
| Design 6, joint 7 | Keep queued actions independent and exclude duplicate owned writes. Never edit child links. Hold unauthorized cross-story deltas for reconciliation because skipping enabled checks could allow incomplete closure. |
| Design 7–8, joint 5–6 and 8 | Tasks 2–6 exercise live freshness after acknowledgment, authored inputs, old and new cycles, shared allocation, missing authority, explicit unknowns, replay, exact recovery and controlled retry. |

The review records contain the reviewer’s final text with trailing whitespace normalized. The CLI was used directly because the peer-review primary registration was unavailable. These reviews assess documents only.
