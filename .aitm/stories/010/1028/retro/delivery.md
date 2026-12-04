# Coverage site delivery

The [public coverage site](https://kburson.github.io/aitm/) refreshed after two distinct
successful Linux trunk commits. Both public JSON files were compared
byte for byte with their exact Actions artifacts. Each report's file
counts and line and branch totals reconcile, and an annotated source
page in each component was fetched and matched.

| Verification | Trunk commit | Evidence |
| --- | --- | --- |
| First publication | `8fb4842856dcf5e260dc192689de0df908a7eb01` | [CI](https://github.com/kburson/aitm/actions/runs/47353073002) · [Pages](https://github.com/kburson/aitm/actions/runs/47353571619) · [Report evidence](first-publication.json) |
| Automatic refresh | `2d6e0d689aab90d6166fec746b9d9b0f742d68c3` | [CI](https://github.com/kburson/aitm/actions/runs/47354147043) · [Pages](https://github.com/kburson/aitm/actions/runs/47354649187) · [Report evidence](second-publication.json) |

The per-file index and archived drill-down metrics were checked for all
303 measured files.
The second publication archive was 3,359,950 bytes.
Its four runner jobs totaled 102
seconds of recorded job wall time. Usage and CI helper coverage reused
the upstream artifact.

The 16 focused renderer cases include missing or invalid inputs,
unconfined source, duplicate tooling coverage, and preservation of an
existing report directory. The [superseded hosted attempt](stale-attempt.json)
skipped deployment and left the newer report's public JSON unchanged. The [operating instructions](https://github.com/kburson/aitm/blob/2d6e0d689aab90d6166fec746b9d9b0f742d68c3/docs/ci.md#browse-linux-code-coverage)
describe the measured scope and complete retries. Delivery is linked to
[PR #1034](https://github.com/kburson/aitm/pull/1034).

Coverage production has three closed implementation stories with their
own reviews and scoped Actuals. Aggregate implementation time and billed
cost cannot be attributed independently.
