[09:52:27]
VERDICT: PASS

This is a static read of the diff and the supplied artifacts. I did not execute anything. The 29 successes in your list match the 34 listed checks minus 5 skipped, and none of the skipped checks is a D1 test. The 10 new tests match the 10 catalog entries.

**Scope and safety evidence**
- **Unbound attachments:** `dependency_source.py::_profile` refuses any non-private key unless a `TrustedApproval` is supplied and matches repo, commit, reference, digest, destination and `source_pin_visible`. `test_profile_checks_pinned_approval_and_destination` covers each mismatch. `private-local-v1` rejects a destination or an approval. `read_dependency_snapshot` re-derives the profile and compares it field by field, so a tampered titles/fields profile fails. It then strips `_approval` from the returned profile.
- **Admission before reporting:** for attachments, `_locations` and `_facts(locations=...)` only read allowed IDs. `_references` drops non-allowed IDs before gap flags are set. `own` and `claims` are filtered before `_graph`. `raw_claims` is captured before `_graph` can add empty entries to the defaultdict. `test_dependency_source_admits_before_reporting` asserts that the hidden ID and "Source" titles are absent from the snapshot's `repr`. Errors are generic.
- **Unavailable vs empty:** `None` means unavailable and `()` means empty. A missing key counts as unavailable. Incoming and outgoing coverage go partial on unresolved or unreadable links, even with zero known edges. Reverse fields never feed coverage.
- **Cutoff:** `_commit_time` is a pure refactor. `_facts` and `_header` defaults keep existing callers on canonical lookup with the same header field set, and the evidence suite is among the passing checks.

**Condition carried to D3 (not blocking D1)**
`TrustedApproval` is a public dataclass, and its digest is checked against the same blob the caller can read. The check proves consistency, not owner authority, and the tests build the approval from the profile bytes. With no registry, nothing can legitimately supply it. D3 must refuse `--attachment-destination` and never build the approval from CLI input or from the profile. D1 itself has no caller that does.

**Optional improvements (none blocking)**
1. **Duplicate `blocking` key:** `_header` rejects duplicates, so one makes the whole story `invalid-story` and drops its valid `blocked-by`. The plan's table says an unreadable reverse field should keep the declarations. It fails closed, but it conflicts with the table. Consider treating a duplicate in `blocking` as an `invalid-blocking` gap only, and add a test.
2. **Whole-second cutoff:** the cutoff is the whole-second committer time, but `updated` and `recorded_at` carry milliseconds. For example, `updated: …19.420Z` committed in the same second as `…19` gives `ineligible-header`, which makes `blocked_by` `None`. A `recorded_at` that late gives `future-event`. This fails closed and follows the design, but same-second automated commits will hit it. Confirm this behaviour at the #133 pins in D4.
3. **Lifecycle diagnostics in restricted profiles:** when a profile omits `state`, only `invalid-state` is suppressed. `missing-journal`, `invalid-journal`, `invalid-event`, `future-event` and `unbound-draft-event` still reach `gaps`. D2 should filter them for attachments, or D1 should.
4. **Coverage scope:** `outgoing` goes partial for every story if any story anywhere has a gap, including a dangling reference. `incoming` also goes partial when a prerequisite's own `blocked-by` is invalid. Both are conservative, but the first could make verified-empty unreachable at real pins.
5. **Repo path equality:** `TrustedApproval.repo` is compared to the resolved path, so an unresolved path is refused. Document it or resolve it in the check.
6. **Output escaping:** approved titles only pass `isprintable()`. D3 must escape them for Mermaid, SVG and Markdown.
