**Verdict: ACCEPT**

Round 1, Grok 4.7 High, independent reviewer. Codex is the author. Head `c62a2c2470e5466dfe04340d83eb430b9bd765b9`, tree `358b45bda0a1965f6056e4e92f06266db5a194f7`, target SHA256 `6bd702462ce829bab55330fce1cc98b8f6eaf4d0d7f188f1b8f256d719a0ab31`.

Reviewed the exact PR #1467 diff against base `ab544314fc64b34ef1e2d3a7eaafbf601a61215a`: admitted-snapshot validation and digest-pinned legacy evidence. No live calls.

Refresh keeps the original store anchor and passes the pin-checked commit into private `_validate_history` / `_walk`. `_oid` supplies that immutable commit for ancestry and migration verification. Approval identity remains the configured branch. `admitted_code` is keyword-only and defaults to `None`, so public callers stay unchanged. The new test covers a branch that advances past the admitted snapshot, a wrong pin, and a missing pin.

Evidence credit is taken only from a deviation equal to `evidence-` plus the canonical index digest. With no pin, reconcile returns `{}`. For the selected open story, one refine estimate must match the header hours, size, and priority. Design and plan must be plain Markdown with portable XPR records under that story and role, and `declared-manual` must be allowed. Native files add only schema, story, and role. Acceptance stamps the declaration hash and input tip at cutover and points review refs at the original body. Delivery credit is the exact current prerequisite set, with manual-bootstrap provenance, a reconciled closed/delivered observation, and an advisory disposition on the existing final terminal transition. Stale, foreign, contradictory, and policy-mismatched input raises `ValueError` before publication. Projection tests cover delivered versus unverified, document readback, and a misconfigured terminal.

Findings: none.

1458