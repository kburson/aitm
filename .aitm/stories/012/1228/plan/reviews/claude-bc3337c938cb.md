[10:21:15]
VERDICT: PASS

This is a static read of the diff and the supplied artifacts. I did not execute anything. The 34 listed checks include 5 skipped (Publish, Core released wheel, HTML coverage report, hosted published-wheel, Pages), leaving 29 successes. None of the skipped checks covers D1. The 2 new catalog entries match the 2 new tests.

**Disposition of the earlier optionals**
- **#1, duplicate `blocking` (closed).** At the `evidence.py` `_header` hunk (~line 672), a repeated `blocking` key now collapses to `"null"` instead of raising. `_references` then returns `None` and records `invalid-blocking`, so the story's `blocked-by` and record survive.
  - The change only takes effect when `blocking` is in `extra_fields`, which only the dependency adapter sets when the profile admits `blocking`. Other `_header` callers never capture the key, so their behaviour is unchanged. The evidence suite is among the passing checks.
  - A duplicate `blocked-by` still fails closed: `_header` raises, the story becomes `invalid-story`, and `test_reverse_duplicates_preserve_authoritative_links` asserts story 3 is absent. This matches the plan's table, which holds on an unreadable required `blocked-by`.
  - `invalid-blocking` does not reach `incoming` or `outgoing`. Both read only `invalid-blocked-by` and missing records, so the reverse hint still never drives coverage.
- **#3, lifecycle diagnostics in restricted profiles (closed).** At the `dependency_source.py` hunk (~line 262), `_LIFECYCLE_GAPS` holds the six lifecycle codes in the plan's table. They are dropped whenever the profile omits `state`.
  - The private profile includes `state`, so its diagnostics are unchanged. The test asserts `future-event`, `invalid-event` and `missing-journal` stay visible there.
  - A restricted profile reports `{2: ("invalid-blocked-by",)}` only, so no journal-derived detail leaks. `ineligible-header`, `future-story` and the ancestry codes still surface because they affect dependency and containment validity.
  - Suppression is applied after `_facts`, so containment folding still uses journal `parent-set` and `child-added` events. Coverage logic does not read the lifecycle codes, so coverage is unaffected.

**Reproduction by hand-trace.** I assumed `story()` writes a default `blocked-by: []` and appends `extra`, because the helper bodies are not in the diff.
- Story 2 with `blocking: [7]` followed by `blocking: [8]` gives `blocking` as `"null"`, so `blocking` is `None`, `invalid-blocking` is recorded and `blocked_by` stays `(1,)`.
- Story 3 with `blocked-by` twice gives `invalid-story`, so it is absent from `records` and `gaps[3]` carries `invalid-story`.
- For the lifecycle test, story 1 has a future event and a garbage journal line, and story 2 has no journal. The private read reports all three codes. The restricted read reports only `invalid-blocked-by` for story 2, `parents == {2: 1}` and `state_source is None` for story 1.

**Carried condition (not blocking D1; unchanged).** `TrustedApproval` is a public dataclass whose digest is checked against the same blob the caller can read. With no registry, nothing legitimate can supply it. D3 must refuse `--attachment-destination`, and must never build the approval from CLI input or from the profile bytes. D1 has no such caller.

**Optional improvements**
1. In `test_reverse_duplicates_preserve_authoritative_links`, also assert `incoming[2]` and `outgoing[2]` are unaffected, so the "reverse hint never drives coverage" property is pinned for the duplicate case.
2. `ineligible-header` still surfaces in a state-hidden profile. It is derived from `updated`, which is not an admitted field. It is needed because it voids `blocked-by`, but D2 and D3 should render it as a generic "declaration unavailable" rather than a timestamp claim.
3. Earlier items still open and deferred, none blocking:
   - the whole-second cutoff against millisecond `updated` and `recorded_at` (check at the #133 pins in D4);
   - global `outgoing` going partial on any gap;
   - the resolved-path equality in `TrustedApproval.repo`;
   - Mermaid, SVG and Markdown escaping of approved titles in D3.
