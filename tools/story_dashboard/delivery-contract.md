# M6 delivery timing contract

`aitm.delivery-time/v1` is the `delivery` object on each `aitm.story-dashboard/v1`
story. The snapshot binds the repository, exact planning commit and UTC `as_of_utc`.
A native leaf admission publishes the same cycle metric in a paired bundle and
`aitm.delivery-source-qualification/v1` receipt. The receipt binds the
installation store, project, story, cycle, original Close, expected publication
parent, provider receipt and independent checkpoint. The original Close bytes
stay immutable.

| Data | Meaning |
| --- | --- |
| `coverage`, `reasons` | `complete`, `partial`, or `unknown`, with source or calculation gaps |
| `actual_ms` | Integer delivery milliseconds, including evidenced zero. Null whenever coverage is partial or unknown |
| `pickup_ms`, `start_ms`, `cutoff_ms` | UTC epoch milliseconds for the first pickup, first admitted work start, and final admitted Done |
| `calendar_ms` | Elapsed time from the first pickup to final Done. Reopen gaps appear here |
| `backlog_ms`, `ready_ms` | Separately observed parking time, including parking before pickup |
| `user_pause_ms` | User-only pause within the counted window, after removing concurrent tool, CI or reviewer activity and overlapping parking |
| `reviewer_ms`, `tool_ms`, `ci_ms` | Direct, role-scoped elapsed time within the measured windows. These metrics may overlap each other |
| `project`, `cycles`, `closes`, `evidence` | Project scope, ordered native cycles and Close operations, and immutable source IDs or digests |

Estimates retain their basis and provenance. Legacy effort and cost are available
as independent projections. Project 24 displays Actual in decimal hours
rounded half-even to four decimal places. The dashboard keeps integer durations.

The leaf calculation adds complete cycles and excludes gaps between them.
The aggregate calculation sums exact child Close contributions and direct
parent orchestration. The production leaf route requires an installed,
prospectively enrolled Core scope and separately observed provider evidence.
An epic needs its own admitted aggregate Close, prospective recorder roster
and independently verified exact child checkpoints before a value can appear.

The #1148 native witness uses its disposable story and cannot assign its value
to the historical tracking issue or production project. A legacy estimate,
effort figure, manually dated status, or dashboard rollup supplies no
qualification by itself.

Native aggregate admission uses the epic planning binding to register its
producer prospectively and pins each direct child's cycle. The original
aggregate Close is evaluated against its parent commit, including the
accepted documents, exact child terminal operations and native aggregate
guard. The parent producer seals against each child's separately read
checkpoint. The aggregate publication carries the exact Close, roster,
bundle and projected milliseconds.

After a controller restart, a trusted endpoint observer can recover a
managed effect using the original forwarding intent digest. The observation
retains the endpoint's actual timestamp and the recorder's later append
timestamp. Production admission independently rereads the endpoint
observation before using its time. A transport without a registered,
readable acknowledgment source holds the value.
