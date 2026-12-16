## 2026-12-16 · #1209 implementation retrospective and signoff

**Agent** Codex worker `metrics1209`, implementation owner for #1209.
**Attempt** 1, including a filesystem correction and integration of updated trunk through [PR #1225](https://github.com/kburson/aitm/pull/1225).
**Verdict** PASS with high confidence in the private projection and synthetic viewer. Shared-batch presentation and live parity remain open for #1210.

I verified GitHub recorded the merge at 22:16:21 UTC with 29 successful checks and five skips. Locally I verified that delivered commit `083e544de584f0bddaca93f3b9c9e531a0060432` has first parent `14c714efeba50eeb256dec5bb2438f13650aaa7c` and second parent equal to reviewed head `942ad693c30a326658ab21711801d0b14da7e829`. Both head and delivery have tree `4446757abc6d79c30d254b890487059b69c16496`. Their diff is empty. I read the independent Claude Sonnet 5.5 PASS for that head. This was off-platform source review. Native GitHub approval was absent.

### Design alignment and evidence

The implementation follows the accepted #1199 plan for a private, optional v2 sidecar alongside the legacy index. It verifies the approved snapshot, scope, report digest, manifest and watermarks, then supplies a restricted projection over the existing local route. The viewer distinguishes gross and net delivery, engagement, effort, diagnostic intervals, coverage and monetary bases. Native keyboard controls expose exact interval endpoints. One agent-hour followed by one unattended CI hour gives two hours of Actual and 0.5 average concurrency.

I compared 113 measures across four Core-produced #1207 synthetic exports. Values, coverage, units and cutoffs matched. The corrected candidate passed 57 current-Core viewer tests, 51 pinned-wheel tests with 21 subtests, and 22 web tests. Reader line and branch coverage reached 100%. Web coverage reached 98.27% lines and 94.58% branches. Ruff, repository checks, build, and installed Chrome keyboard and historical preview smoke passed. The coordinator repeated viewer tests and browser smoke after merging updated trunk.

### Misses, lessons and limits

My first candidate used three direct filesystem reads. Hosted file checks caught the violation. I moved all three behind Core's regular non-symlink reader, tested each unavailable input and reran the unchanged guard. Run the full repository checks before the first handoff and reserve an external private directory for historical preview output.

Shared work appears as scoped measures. There is no dedicated shared interval lane. The axis renders only supported evidenced intervals. Confirm the shared-batch interpretation of AC1 during #1210 and preserve unknown child attribution. The viewer-local manifest schema matched the four exports tested. Future disposition changes need another compatibility check.

The CLI accepts one independently trusted current pin. The operator supplies the estimate basis and must refresh the pin after repricing. The demo and reader tests do not exercise a valid real sidecar end to end through the CLI or its demo conflict check. The pinned legacy failure case can fail at lazy import. Snapshot projection constructs fresh story dictionaries on each read. Add a successful CLI fixture and assert each named measure separately before claiming live parity.

Viewer hours use three decimal places at most, with positive values below 0.001 labelled separately. Board hours use four-place half-even rounding. Compare original milliseconds first and verify each display independently. Ratios retain Core's decimal string. No live enrollment, board parity, hosting, or epic qualification is certified here.

### Partial timing

All times are UTC on 2026-12-16. My observed implementation and correction windows were 21:21:27–21:28:46 and 21:42:34–21:43:43, including local tool waits. I observed no owner wait in those windows. Signoff verification began at 22:16:42. These observations do not establish continuous engagement, agent-hours or an independent delivery acknowledgment.
