ACCEPT

Base `472dea82899fd2ee66372bb458ecd3c8c243555a`. Head `dcb229fd4ab4e6f53af1b4874f4c9bf08307aacf`. Tree `329b4e38baaeb78306107808a897b373cbdc0ef9`.

Findings: none.

The installed primary path admits only an owner-signed schedule whose pin covers the destination, credential selectors, reader hash, journal identity, active file, remote URL, revision, operation, action digest, subject numbers, and permit bundle. Revocation is the active-file pin, rechecked on admit, read, consume, and immediately before one HTTPS attempt. Permits are lookup-only, owner-signed in the `aitm-permit` domain, primary-only, and expiry-bound to the schedule. `consume` inserts the full preimage once under the stable key and arms only that row. `exchange` drops the arm before validation, refuses an unclaimed or replayed send, and disarms again in `LocalRoute._send`’s `finally`. The writer read shortcut is only `GET repos/{repository}` and `POST graphql` of the installed schema for the selected project. Issue and option reads stay on `observe`. The bot process allows only the issue GET shapes, the exact item query, and verifier-signed fact kinds. It rechecks a non-push, non-updating account and live ref SHAs, and signs only with the reader key in `aitm-read`.

The issuance seam keeps the default marker for existing issuers. This launcher alone sends the precomputed `aitm-connection/v1` body, requires a verifier fact binding that marker to the published reservation and claim, and stores that digest once per semantic key. A changed claim, missing binding, or second insert does not send. Refinement covers size and estimate only, requires `W is True` for absence, treats an unclaimed equal as unchanged, and verifies a receipt for a claimed equal. Session mounting refuses a missing session. The Close and merge adapters keep Core on the decision path. The legacy pilot path is untouched.

The workflow split matches the stated Core boundary: `test_connection.py`, `test_connection_fields.py`, and `test_connection_session.py` are omitted from the pinned-Core job and run only with candidate Core on `PYTHONPATH`. The disconnected tests cover lost reply, restart, competing inserts, revocation before send, stale permits, reader nonce and merge facts, field limits, unmounted signoff, and merge lease mismatch.

This accepts the reviewed diff only. It grants no live qualification, closure, push, or operational authority.

END-1466