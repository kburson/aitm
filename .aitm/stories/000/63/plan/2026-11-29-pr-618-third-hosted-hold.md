# C62 third hosted qualification hold

[Core CI 46357547284 attempt 1](https://github.com/kburson/aitm/actions/runs/46357547284/attempts/1) started at `2026-11-30T05:08:01Z`. It verified the exact merge candidate and passed the Core unit-test floor from the full collection. The locked Core product step reported 5% progress at `05:10:41Z` and was canceled at the eight-minute job limit at `05:16:14Z`, with no final product, tooling, or lint result. The previous candidate reached 66% before cancellation. The logs do not identify an individual test that accounted for the slowdown.

| Candidate identity | Value |
| --- | --- |
| Integration base and first parent | `3a51d84b9b0ee2ae50db83bf735458d0f4b88165` |
| Source head and second parent | `368cba052e265306bf9b0ba3b91ef73d67238d86` |
| Synthetic merge | `b2600cc69ae36c27c2c4b97ef85edefd424ce6b2` |
| Tree | `a66e89944a3a7364ef87c1ce38c178771de0b90c` |

[Repository CI 46357547426](https://github.com/kburson/aitm/actions/runs/46357547426/attempts/1) passed at `2026-11-30T05:12:44Z`. The trusted verifier from the exact clean target base passed at `05:13:21.649997Z`. Hosted collection was Core 1,309 unit and 108 integration out of 1,417, and Usage 1,644 unit and 142 integration out of 1,786. Local locked C01, C29 and C62 coverage passed, including the shared Git and installed local Git contracts.

The coordinator requested one unchanged rerun at `2026-11-30T05:17:38Z`. [Attempt 2](https://github.com/kburson/aitm/actions/runs/46357547284/attempts/2) started at `05:17:42Z`. Native #63 and #483 remained Open and Dev. PR #618 stayed draft with zero readiness or governed source-review attempts. The retry is a CI operation and introduces no lifecycle transition.
