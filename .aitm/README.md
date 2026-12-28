# `.aitm/` layout

Hand-built until the core exists. The core will own this layout once it ships.

```
.aitm/
  ideas/<YYYY-MM>/<YYYYMMDD-HHMM>-<slug>.md        parking lot: one file per idea
  drafts/<YYYY-MM>/<YYYYMMDD-HHMM>-<slug>/         brainstorming before a story exists
      draft.md
      attachments/
  drafts/discarded/<YYYYMMDD-HHMM>-<slug>.json     one file per discarded draft (title, reason, last SHA); no shared append files
  stories/<bucket>/<id>/                           bucket = id // 100, zero-padded to 3 digits
      story.md                                     frontmatter + human-readable story (generated sections)
      events.jsonl                                 append-only event log (authority for state and timing)
      draft.md                                     the graduated draft, moved here at graduation
      design/   <design docs>   reviews/
      plan/     <plan docs>     reviews/
      retro/                                       agent sign-off retrospective
      attachments/
  review-index.md                                  story review folders and historical paths
```

## Rules

- Paths are computed from the story ID only. Never group by epic or state; those live in frontmatter.
- Epics are stories. Parent/child links live in frontmatter, not in nested folders.
- Done and abandoned stories never move, so links never break.
- Each file has exactly one writer. `<details>` JSON blocks in `story.md` are generated output and are never parsed back.
- A local SQLite index (gitignored, rebuildable) will sit on top of these files once the core exists.

## Peer reviews

The [story review index](review-index.md) links to each story's review folders and records the original paths of relocated bundles. Add a link when a story gains its first review folder for a phase.

Store each story review bundle beside its reviewed artifact:

- Spec reviews go in `stories/<bucket>/<id>/design/reviews/` under `.aitm/`.
- Plan reviews go in `stories/<bucket>/<id>/plan/reviews/` under `.aitm/`.

For `ai-peer-review start`, pass the repository-relative story review folder as `--reviews-root` and use `--review-path-template '<date>-<name>-<record-id>'`. For a recovery attempt, use a fresh bundle path inside the same story review folder.

When relocating finalized evidence, keep the original file bytes and add the commit-pinned original path and current path to the index. Historical event and receipt paths resolve against the pinned evidence tree.

## Lifecycle

1. **Idea** — parked in `ideas/`.
2. **Draft** — brainstormed in `drafts/`.
3. **Graduation** — a GitHub issue is created, the draft folder moves to `stories/<bucket>/<id>/`.
4. **Design** — written and peer-reviewed inside the story folder (Backlog state; Backlog exit requires an accepted design).
5. **Refine → Ready for Plan → Plan → (JIT) → Develop → Test → Review → Done.**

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
