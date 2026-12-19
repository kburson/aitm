# #1249 Q3 · Hosted graduation acknowledgement proposal

**Parked pending research.** The proposed fixes and estimates below are hypotheses only. Test durable completion in #1344, issuance in #1345 and migration in #1346 before deciding whether any correction is needed. No implementation or live authority.

## A · Persist verified completion · 3h

1. In Core unit tests use injected snapshots, GitHub observations and an in-memory store. Start with a valid GitHub graduation and outstanding project-backlog action. Show that current local receipt validation correctly refuses it and no hosted receipt can discharge it. Keep this refusal for local-format receipts.
2. Add a distinct typed hosted receipt and finalization contract in Core providers and store validation. Bind installation, authority, issuer, repository and issue IDs, project and item IDs, operation and action, graduation marker origin, published planning revision, expected field IDs and values, policy and authenticated observation digest. Validate against trusted publication inputs at the write boundary. Never trust caller-provided completed status alone.
3. Require the protected planning compare-and-swap, immutable original operation, exact matching completion and independent replay. Reject altered or stale bindings, unproved ancestry, duplicate identity, forged proof, partial read, manual drift, missing authority and conflicting completion. Keep unrelated, legacy and local records unchanged.

## B · Reconcile and prove restart · 3h

1. Wire the explicitly injected GitHub projector and Core graduation readback. Derive unresolved actions from immutable intent minus valid completion. Authenticate before any read or effect and check the target again immediately before each mutation.
2. Use fake transports for lost acknowledgement before and after each write. After uncertain delivery observe before any effect. Require durable sender exclusion, no blind retry, fresh readback and no second send after restart. Simulate a crash after GitHub success but before planning publication, and another after publication but before acknowledgement. Reopen on independent snapshots. Drift or incomplete proof must hold.
3. Demonstrate both subjects on disposable copies with no live credentials. Check the queue before and after restart, independent board evidence, exact operation counts and untouched controls. Repeat affected suites, documentation and independent source review before Q4. No hosted exercise before Q6.

A board field digest alone does not prove durable Core completion. Clearing pending history, emitting local receipts for GitHub and reusing old projections are excluded.
