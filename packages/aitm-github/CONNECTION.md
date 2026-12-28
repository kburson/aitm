# Installed connection for one parent and one leaf

Use a trusted Python 3.13 launcher with reviewed Core and GitHub wheels. Run one invocation per isolated process from the selected, established installation. Keep the launcher, credential profiles, trust inputs, journal and reviewer evidence outside submitted changes. Do not put the checkout on the Python import path. Use an isolated environment with trusted Git configuration, no URL rewrites, helpers or hooks controlled by candidate code, and a clean process environment. Installed Core owns Git operations. Enabling the extension alone grants no authority.

## Local inputs

The entry point is `aitm_github.connection_entry.run(local, schedule, signature, action, projection=None)`. It accepts trusted Python objects and a JSON-compatible action. No account or repository defaults are selected.

1. Construct `configured.Destination` with the installed repository name, immutable ID, namespace, store UUID, planning remote, full refs, policy and workflow digests, Project coordinates, fields and options, primary and bot account names and numeric IDs. Set reader to the bot ID. Select matching fetch and push URLs for both remotes. Use the user-configured code revision.
2. For signoff and audit, set keys to None. For other actions select three independent Ed25519 public key blobs in `connection_trust.Keys` through protected configuration. The owner approves, the independent verifier checks the underlying evidence, and the isolated reader observes and signs. The launcher has no signing keys. Supply `Credential` with an absolute GitHub CLI executable, SHA-256 and a dedicated configuration directory. The primary profile is unchanged. The reader uses a different profile with repository and Project read access only. Keychain availability and account separation must be verified independently.
3. Provision exactly one private persistent `Journal.create(path)` in an owner-controlled directory as a separate setup activity. Preserve its identity and reopen via `Journal(path, identity)`. Use one shared journal across invocations and grants. Do not replace, roll back or recreate it after an error. Restrict local access and retain backups. An administrator able to rewrite local state is outside this trust model.
4. Build `connection.Local` with the destination, keys, primary credential selector, absolute protected reader launcher and hash, journal, owner-controlled active digest file, URL and code revision. Pin the launcher environment and its dependencies independently. The reader executable is a fixed trusted bridge to the isolated reader identity. An ordinary same-account executable provides no key isolation.
5. Use `Schedule` with a unique identity, operation, UTC start and end in Unix seconds, exact local planning tip, `source.digest(action)`, known parent and leaf numbers and a tuple of exact `(Effect, Permit)` pairs. Before allocation bind the prepared source in the action. Leave unknown numbers unset. Renew authority on changed inputs. For read-only recovery use an empty effects tuple. The owner signs the schedule pin, then independently enables that exact hex digest in the active file. Withdraw it to revoke. An owner signature never substitutes for current independent evidence.

## Closure evidence

For signoff and audit call `run(local, schedule, action=action)` with empty effects. Set both Witness keys and signing_key to None. Use the same fact filename and current refs described below. Include the exact request in the record instead of a signature. The reader returns the nonce and value. The local journal retains the request, result and schedule reference. The retrospective identifies the acting session.

## Signature and observation contract for other actions

Use the installed `source.digest` (RFC 8785, SHA-256). SSH signatures are armored strings without trailing whitespace over the ASCII hex digest without a newline. Use Ed25519 and the indicated SSH signature namespace. No secret is part of the payload.

| Authority | Namespace | Digest input |
| --- | --- | --- |
| Owner | `aitm-schedule` | Use `schedule.pin(local)` directly |
| Owner | `aitm-permit` | `["permit", effect.fingerprint, expires]` |
| Verifier | `aitm-fact` | `[key, start, end, refs, value]` |
| Reader | `aitm-read` | `["read", challenge, value]` |

Run `connection_reader.Witness(...).serve()` once for each stdin request in the protected reader environment. Supply the same independently pinned destination, operation, bot selector, public keys, absolute facts directory and reader signing key. The reader allows only known queries. It checks identity and actual access, observes the API, validates verifier inputs and signs for the current nonce. It accepts no caller-provided answer.

For a fact request the independent verifier must make a current signed JSON record available as `<key>.json`, with key computed as `digest(["aitm-fact/v1", asdict(destination), operation, request])`. The record contains start, end, refs mapping both full ref names to current commit IDs, value and signature. References must still match GitHub. The verifier must independently verify the exact native records, claim, eligible source, publication, field basis, current writer suppression, approval, review, CI and receipt attribution as applicable. The prior request binds the schedule pin and exact initial tips. For issuance the current Core reservation and random first claim only exist after publication. The independent verifier must observe those publications and provide the matching signed fact before the reader can accept them. No free-form or unconditional signer is supplied. Preflight this operational capability before starting a real issuance. Without it a Core claim can remain pending indefinitely.

## Actions

All action fields are covered by the schedule. Use the installed types for the exact field names. The supported action modes are limited to the following.

- `issue` accepts a complete prepared GraduationIntent JSON object under `intent`. Use an independent fresh UUID4 hex approval ID as its operation ID. `connection_issuer.creation_effect(destination, intent)` gives the exact advance effect. Core still chooses its own operation and dispatch token. Preserve the original approval ID and journal across recovery.
- `resume` requires the same approved intent and the retained `reservation` operation or semantic key. It cannot dispatch a mutation. To acknowledge Project publication include the serialized `grant` and pass a separate projection tuple of Local, Schedule and signature. Bind that schedule to `["ack", action["grant"]]`, the projection operation and a separate active file. A pending result requires observation.
- `link` links only the selected leaf to its parent. `join` uses story and issue node. `transition` adds item, prior and desired option IDs. Use separate exact approvals for newly discovered items.
- `initialize` and `audit-field` require story, issue node, item, field (size or estimate), native value, publication, basis and expected status option. Explicit W approval for missing-only initialization must be bound as boolean true. Equal without claim means unchanged. A prior claim needs independent evidence. Never overwrite a conflict. Check both fields again after publication.
- `pickup`, `test`, `promote`, `review.pass`, `deliver` and `signoff` supply the selected story, active binding, generation, session and exact phase inputs in `connection_session.Session.arguments`. Signoff and `audit` use the current scope, issue, previous and terminal option IDs and configured ordered slots. Verify current captures, the actual manual PR and its CI, then Core's publication and terminal evidence. No automated PR or dependency mutation is supported.

For `signoff`, leave schedule `effects` empty. If interrupted, reuse the same workspace, operation and scope. AITM keeps the original values locally, applies only missing updates and records the verified changes with the terminal receipt in one commit.

## Stop conditions

Read the Core result including pending actions. An HTTP response or process exit alone is insufficient. After any missing receipt, timeout, stale observation or unexpected writer, stop, preserve the journal and reconcile with independent current reads. Never clear a claim to retry. An unconditional Project change still risks an intervening human edit. Require a separately authorized single-writer window, paused competing writers and post-publication audit. No command here establishes deployment approval, readiness or real-world isolation.
