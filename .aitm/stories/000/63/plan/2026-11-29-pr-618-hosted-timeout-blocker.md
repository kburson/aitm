# C62 held at the hosted Core CI time limit

The exact [draft PR #618](https://github.com/kburson/aitm/pull/618) requires a successful hosted Core CI job. The three attempts on this candidate all concluded `cancelled` at the existing eight-minute job limit. Repository CI and the trusted exact-base verifier passed. Hosted full Linux collection for Core was 1,309 unit and 108 integration out of 1,417 (7.62% integration). Usage was 1,644 unit and 142 integration out of 1,786 (7.95% integration). Both floors and strict integration ratios passed on collection.

| Identity | Value |
| --- | --- |
| Integration base and first parent | `3a51d84b9b0ee2ae50db83bf735458d0f4b88165` |
| Source head and second parent | `368cba052e265306bf9b0ba3b91ef73d67238d86` |
| Synthetic merge | `b2600cc69ae36c27c2c4b97ef85edefd424ce6b2` |
| Tree | `a66e89944a3a7364ef87c1ce38c178771de0b90c` |

| Hosted run | GitHub result | Observed UTC evidence on 2026-11-30 |
| --- | --- | --- |
| [Repository CI 46357547426](https://github.com/kburson/aitm/actions/runs/46357547426/attempts/1) | Success | Completed at `05:12:44Z`. Exact-base trusted verifier passed at `05:13:21.649997Z`. |
| [Core CI 46357547284, attempt 1](https://github.com/kburson/aitm/actions/runs/46357547284/attempts/1) | Cancelled | Job started at `05:08:01Z`. Product progress reached 5% at `05:10:41.4958455Z`. Test step cancelled at `05:16:14.3826411Z`. |
| [Core CI 46357547284, attempt 2](https://github.com/kburson/aitm/actions/runs/46357547284/attempts/2) | Cancelled | Rerun requested at `05:17:38Z`. Job started at `05:17:42Z`. Product reported 1,416 passed and 1 skipped in 470.11 seconds at `05:25:42.3682847Z`. Tooling reported 1 passed and lint reported all checks passed. The job was cancelled at `05:25:43.0958268Z` and concluded cancelled at `05:25:45Z`. |
| [Core CI 46357547284, attempt 3](https://github.com/kburson/aitm/actions/runs/46357547284/attempts/3) | Cancelled | Final unchanged rerun requested at `05:26:34Z` after the previous run reached tooling and lint. Job started at `05:26:37Z` and reached 5% at `05:29:04.1391610Z`. Test step cancelled at `05:34:50.6238671Z`. The coordinator observed the terminal run at `05:34:58Z`. |

The [previous accepted C43 hosted run](https://github.com/kburson/aitm/actions/runs/46352539818/attempts/1) completed the Core product suite in 341.83 seconds. During the final rerun, a local exact-head locked diagnostic reached 80 passing tests before the coordinator stopped it at `2026-11-30T05:35:11Z`. Its longest completed tests included unchanged C19 draft identity (129.13 seconds), C22 graduation links (126.24 seconds), C20 identity once (112.87 seconds), C21 two-clone allocation (98.57 seconds), and C26 exact content (79.04 seconds). These local macOS measurements identify cost in inherited integration coverage. The hosted log does not time individual nodes. The focused locked C01/C29/C62 suite passed locally with five tests, including the unchanged C29 shared Git contract and the new installed C62 local Git contract. Local tooling and lint also passed.

The coordinator reread native Project 24 at `2026-11-30T05:35:05Z`. #483 and #63 are Open and Dev. #50 is Closed as Completed and Done under [its verified closeout](../../50/retro/2026-11-29-50-delivery.md). #64 and #58 are Ready for Planning at ranks 30 and 40. PR #618 is draft, with zero readiness events and zero governed source-review attempts. The integration ref remains at the #50 landing and `trunk` at `510d3e5655fd41c9247fb21a25de3da9bb78036a`. Hosted waits are passive, with boundaries retained above and in the session. This qualification hold introduces no runtime or Project state transition, completion Actual or implementation clock.

The sequence is held at #63. Changes to inherited integration fixtures or the hosted workflow require a separate owner scope decision. Resume at #618 with a successful hosted Core CI job for the exact candidate, revalidate both hosted qualifications and the trusted verifier, and proceed to readiness and independent source acceptance.
