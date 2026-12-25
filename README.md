# aitm — planning branch

This branch holds all story planning and tracking data for [kburson/aitm](https://github.com/kburson/aitm).
It is a sister of `trunk`, not a feature branch:

| Branch     | Holds                                                      | Merged into the other? |
| ---------- | ---------------------------------------------------------- | ---------------------- |
| `trunk`    | Deployable implementation code                             | Never                  |
| `planning` | Ideas, drafts, stories, designs, plans, reviews, events    | Never                  |

Both branches are protected: no deletion, no force-push, no history rewrite.
`planning` only ever moves forward. Commit-pinned file links preserve the original record when a file moves.

Before designing or reviewing work, read the [product architecture requirements](.aitm/stories/000/1/design/product-requirements.md).

Start at [`.aitm/README.md`](.aitm/README.md) for the folder layout.
Use the [story review index](.aitm/review-index.md) to find review evidence by story.

For backlog work, use the [Local Blocked-By sync guide](https://github.com/kburson/aitm/blob/trunk/docs/blocked-by.md) to reconcile GitHub relationships and planning before reading or updating dependencies.

For the retained review and experiment evidence, use the [November 2026 archive retention index](docs/private-review-archive-retention.md).
