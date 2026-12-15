## sourceplan 

Claude Sonnet 5.5 input SHA256 50437f6184da17827885e4ab5faf5f9a5dd77f3295de0d7a16ca3e28eda346ab 

[21:50:00]
**Overall: FAIL.** The plan is sound in direction, but four gaps need fixing before it can be accepted. I reviewed it only against the approved design, and the bounded live input still needs owner approval.

**#525: FAIL**

Blockers:
1. **Handoff deliverables are missing.**
   - AC3 and the design require a published versioned source schema, the deterministic fixture and a sanitized capability receipt.
   - The schema must pin the media type, digest rules and ordered field selection. The receipt must give the schema, capability and wheel versions, the allowed repository and bounds, cutoff semantics and covered/unsupported source kinds. It must also carry replay provenance.
   - The plan only publishes the wheel hash, tree and commit. Add these deliverables and a check that #522 can consume them.
2. **The request digest and cursor binding are underspecified.**
   - The plan pins "request digest" and a cursor, but the design binds cursors to canonical source identity, cutoff, selected fields and expected page state.
   - State that the request digest covers repository ID, cutoff, ordered field selection, the ordered issue inventory and the predicate digest.
   - Define single-use cursor behavior against bounded transient retries. A retry of the same page must not read as a stale cursor. A process restart must give an explicit incomplete result, not silent resumption.
3. **The predicate grammar and receipt counts are untested.**
   - Add refusal tests for these cases:
     - unsupported predicate version
     - regex or callback input
     - no literal body match
     - more than 16 entries per list
     - a literal over 256 UTF-8 bytes
     - an inclusive window outside the cutoff
   - Add a test that an author filter works without emitting actor IDs.
   - The receipt must carry per-issue, per-page evaluated and selected counts with predicate ID, version and digest. It must also carry the PR-exclusion count. The plan names only "exclusions".
4. **The live gate and close conditions are loose.**
   - State that #525 does not close, and M7 does not accept the handoff, without the approved live receipt. The receipt needs the approved issue and comment limits, cutoff and expected evidence markers.
   - Treat the numeric identity 1229884288 as an unverified constant until it is confirmed live. The design names only the repository. A mismatch must refuse before any collection.
   - Prove that repository refusal makes zero data-transport calls.

**Not blockers:** the lazy extension factory and the no-Core-edits approach match the design. The test list is otherwise good (null/empty bodies, post-cutoff flags, rate limit, permission, malformed data and discovery with and without the provider). The 3.75h estimate looks tight for this scope, but it is under the 4h per-child cap.

**Verdict:** FAIL until items 1–4 are added to the plan.

Cached input 20453 new input 11872 output 3346 

## sourceplan2 

Claude Sonnet 5.5 input SHA256 6f9c7dc5a3c9f5a4a9fa05916291acfa75d802ba96c9ed1a9543697d2e2095e5 

[21:50:40]
**PASS**

- **Story #525:** No material blockers. The plan covers all four acceptance criteria:
  - The pinned multi-page fixture, the refusal cases and the incomplete/unavailable/empty distinction.
  - A bounded live read of issue 2171 with sanitized proof.
  - A versioned schema and receipt with provenance and replay limits.
  - Landing independent of Project, PR, M3 and the parent epic.
- **Overall:** The amendments close the earlier gaps:
  - Identity is checked before any collection.
  - Cursors and request digests are bound and single-use.
  - Rate limits are never retried early.
  - The live scope is exact, with a required match and a fixed cutoff.
  - The wheel is published with its hash, tree and commit, with independent review and landed readback before close.

Non-blocking: 3.75 h looks tight for a separate wheel, the CLI factory, a large fixture matrix, review and a live receipt. Re-estimate at JIT if it overruns.

Cached input 20453 new input 12436 output 1748 

