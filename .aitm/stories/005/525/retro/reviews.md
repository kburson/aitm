## sar

Claude Sonnet 5.5 input SHA256 4564c8c9047b22f3cce217f906b2b9013e2635ff5d8a6d42ef9dfb30165dcf9b

[21:58:00]
**Overall: FAIL.** The scope, identity, cursor, privacy, inventory and no-write design is sound. Four material blockers remain.

**#525, by acceptance criterion**

1. **Installed fixture and refusals: FAIL**
   - **Rate limit vs permission:** `_fetch` treats any 403 or 429 carrying `x-ratelimit-reset` as a rate limit. GitHub sends that header on every response, so a real permission 403 returns a bogus `retry_after`. Require `x-ratelimit-remaining == "0"`, or a documented secondary-limit signal, before using the reset. A `Retry-After` HTTP-date raises `ValueError` and silently drops the delay. A secondary-limit 403 with no headers also carries no delay.
   - **No cause code:** `unavailable` and `incomplete` carry no reason. M7 cannot tell wrong repository, permission, missing page and rate limit apart, except by `retry_after`. Add a reason enum.
   - **Silent drops:** an issue created after the cutoff is skipped, and the scan still reports `complete` with no counter. Out-of-cutoff comments are not counted either. The receipt therefore cannot reconcile rows against `evaluated`, and the consumer cannot see that the cutoff excluded an issue. Add per-page `rows` and `post_cutoff` counts, and flag cutoff-excluded issues.
   - **Public `get` parameter:** `Reader(selection, get=...)` lets callers inject any transport, which weakens "no arbitrary host or transport in the public API". Make it private or test-only.
   - **No future-cutoff check:** the cutoff is not checked against acquisition time.

2. **Live bounded read: PASS on inputs, with a provenance gap**
   - The receipt matches the approved selection: issue 2171, cutoff, page size 1, limit 100, `timing-log` v1, no actors, three pages, one selected comment, no after-cutoff flags and a complete status.
   - I could not recompute the wheel hash, the digests or the trailing `b615…` digest without tools. The trusted verifier must do that.
   - `acquired_at` is local time, taken after the scan finishes. Use UTC and record it at scan start.

3. **Versioned interface and receipt: FAIL**
   - **Missing fields:** the receipt has no tree and no explicit replay-limitations field, only `cutoff_rule` and `unsupported`. The binding amendment requires wheel version, source, tree and hash, plus replay limitations.
   - **Undocumented receipt:** the README lists the record field order but not the `aitm.github.receipt/v1` fields. Document them.
   - **Receipt records lack `kind`:** a comment ID and an issue ID can collide in the `id` field.
   - **Shallow verifier:** `verify_receipt` relies on the digest pin. Beyond that it checks only the scope, version, wheel and revision, and the set of page-zero issue numbers. It does not check page continuity, the per-page predicate hash, the repository ID, `covered` or `unsupported`, or that records agree with page counts. Harden it and add negative tests for a wrong trusted digest, a wrong revision and wrong page contents.

4. **Independence: PASS.** There are no Core edits, and no Project, PR, protection, M3 or write paths. The diff touches only the provider package and its workflow.

**Tests (blocks #1 and #3)**
- Only one literal digest is asserted, for the comment record. The page bytes, predicate, request and selection digests, and the receipt digest are not pinned. The fixtures are built with `json.dumps`, not exact pinned JSON.
- Each predicate operator (prefix, contains, window, actor) is not shown on its own to exclude a non-match. Null and empty comment bodies are not tested.
- Disabled discovery is not tested. `commands()` and the `doctor` CLI are not tested.
- `_public_get` is untested: redirect refusal, headers, no credentials, and the 8 MiB bound.
- Retry exhaustion (two 5xx responses) and the `x-ratelimit-reset` path are untested.
- A wrong numeric ID in the `Selection` and a wrong `full_name` from the server are not tested.

**CI and trusted verifier:** I treated both as separate gates and did not assess them. The CI step prints the wheel hash but does not compare it to the receipt pin.

Cached input 0 new input 33581 output 17479

## sar2

Claude Sonnet 5.5 input SHA256 c2a515928086a5b1e6c3c6f8b1e7ab018b46bf52a64cc0383fb277168e5608e7

[22:01:42]
**Overall: PASS.** I found no material blockers. This is a read-only review. I couldn't run tests, recompute RFC 8785 digests, or see CI logs.

**Story 1: installed adapter, pinned fixture, refusals: PASS**
- The fixture covers wrong repository, missing page (404), stale and cross-reader cursors, rate limit (`Retry-After`, reset header, and permission vs rate-limit 403), identity mismatch and malformed locators.
- It also covers an excluded PR, null and empty bodies, post-cutoff flags, every predicate operator including a hidden actor, count mismatch and transient retry.
- Wrong scope fails in the `Selection` constructor with zero transport. An identity mismatch makes no issue call.
- Unavailable (no admitted scan), incomplete (admitted scan, bounds not proved) and complete-empty are distinct.
- The reader never sleeps. A retry-after is raised before any transient retry.
- Installed discovery is tested enabled and disabled. CI also asserts no installed declarations before the provider is added.

**Story 2: bounded live read: PASS**
- The receipt matches the approved input: issue 2171, cutoff 2026-12-15T03:50:00Z, page size 1, limit 100, predicate `timing-log` v1 contains "Timing Log", no actors.
- It has 3 pages, 2 expected comments, 1 selected comment, an issue record and a pre-cutoff acquisition at 03:59:41Z.
- It carries only IDs, locators, hashes and counts. Page and record structure is consistent with `_consistent`.

**Story 3: interface and receipt: PASS**
- The README publishes the schema, field order, digest rules, cutoff semantics and replay limits.
- `verify_receipt` pins a trusted digest, wheel, revision, tree and the consumer's selection. The tests cover wrong wheel, wrong cutoff, wrong pin, wrong revision, a tampered page and a dropped page.

**Story 4: independence: PASS**
- Transport is anonymous HTTPS GET to a fixed host with no redirects and an 8 MiB body bound.
- There is no credential, write path, Project or PR code, and nothing from Core is edited.

**Non-blocking notes for the separate gates**
- The unlabeled final line (`4186a00e… 2`) is presumably the canonical receipt digest. The trusted verifier must pin it independently, and it must also confirm the wheel hash `a91c2899…` against the CI-built wheel. No build log was supplied here.
- Numeric repository identity is checked only at scan start. Later pages rely on name-based paths and locator checks, which fail closed.
- A malformed rate-limit header is labeled `identity` or `invalid-page` with no `retry_after`. It fails safe.
- Fixture pages are built with `json.dumps` at runtime. The issue page and issue record digests aren't pinned, and there are no negative verifier tests for `source_tree` or a tampered record digest.
- `doctor` doesn't distinguish live-qualified from installed and enabled.

Cached input 21307 new input 33017 output 15436

## xpr

Claude Sonnet 5.5 input SHA256 93135bc7365b42449c24037403324d157a79bcd819d1d79d875caab39e7ed8ad

[22:47:43]
**Overall: PASS.** I found no material blockers. I reviewed the supplied text only. I did not recompute any digest or the wheel hash.

**Story 1: installed adapter, fixtures, refusals: PASS**
- Wrong scope fails in the `Selection` constructor, so no transport call is made. An identity mismatch makes no issue call.
- Rate limit is separated from permission: a reset header counts only when `x-ratelimit-remaining` is `0`. `Retry-After` accepts seconds or an HTTP date, and the reader never sleeps.
- Cursors are bound to the request digest and used once. Stale and cross-reader cursors return `incomplete` with no transport call.
- Transient 5xx gets one internal retry before the cursor advances.
- Filtering and counts: post-cutoff, PR and page counts are recorded. Each operator is tested, including the hidden actor.
- Discovery is tested enabled and disabled, with `doctor` and `_public_get`. Literal digests are pinned for the comment record, the page, the request, the predicate and the receipt.

**Story 2: bounded live read: PASS**
- The receipt matches the approved input: issue 2171, cutoff 2026-12-15T03:50:00Z, page size 1, limit 100, `timing-log` v1 contains "Timing Log", and no actors.
- It has 3 pages, 2 expected comments, 1 selected, and a complete status. Page and record counts reconcile.
- It carries only hashes, IDs, locators and counts.

**Story 3: interface and receipt: PASS**
- The README documents the schema, field order, digests, cutoff rule, replay limits and receipt header.
- The receipt carries the tree and wheel pins, a `replay` field, and `kind` on records.
- `verify_receipt` checks the pin, wheel, revision and tree, selection binding, page continuity, predicate hash and record linkage. The negative tests cover those cases.

**Story 4: independence: PASS**
- Transport is an anonymous GET to a fixed host with no redirects and an 8 MiB bound.
- No Core, write, Project or PR paths are touched.
- Hosted checks are all green. The skipped jobs are release, publish and Pages jobs, which are expected to skip for a private release. Head, tree and base match the verifier JSON.

**Non-blocking notes**
- The CI step prints the wheel hash but doesn't compare it to the receipt pin. The trusted verifier must do that. The PR text says both builds gave `a91c2899…`.
- I could not review `external_call_policy.json`, because it was omitted.
- The verifier JSON's `verified_at` (04:04) predates the Core installed-wheel and qualification jobs (04:46). The rollup now shows all of them green, so the landed readback should use the final rollup.
- The acquisition (03:59:41) came after the cutoff (03:50), as the handoff says. Make sure no landed text says the acquisition was before the cutoff.
- `doctor` doesn't distinguish "installed" from "live-qualified".

Cached input 21307 new input 36419 output 4313
