# #1446 · Verify the isolated adoption launcher

At the same Core 0.1.0 label, the installed PATH command at 0edce47af26f lacks all three injection ports. A version check would pass. Qualify the explicit private macOS installation for this adoption rehearsal only. The check must run outside the possibly stale package, before using it. No PATH lookup for aitm, global installation, provider connection, authorization, general release selector or adapter decision.

## Reviewed inputs

Trusted tool from the reviewed checkout, absolute private venv root and wheel directory supplied by the operator. Bind these fixed SHA-256 pins independently of the installation. No reading expected hashes from the target's RECORD or generating them from the candidate on first use.

| Input | SHA-256 |
|---|---|
| CPython 3.13.9 macOS arm64 executable | b64058cfba60c56399509ef923a2b39457c621095583aaff7488c93f1ee9e60a |
| uv console script after its exact absolute bin/python shebang and LF | f430f746ca3a57eb562d7f2f73e23a18311894235505e17174d7d221b84bc7b4 |
| aitm_core-0.1.0-py3-none-any.whl | 8aed8880e9879ef819130774b565ef25183c6476109629dfb9d2766bc86ced14 |
| aitm_github-0.2.0-py3-none-any.whl | a30b5b7c07604f9e558667ff7e0874eb1ebe557d88ef3c0b1e1f4528e36c86fa |

Selected source d948ddf54473c4339650adbe1e22c1791306191a includes the landed #1445 mapper. The retained Core wheel matches that tree. GitHub payload is unchanged from 4637c7bc4. Prove both against source on replay. Treat the OS, trusted bootstrap, standard library, locked third-party dependencies and private, quiescent directories as trusted. No claim against hostile concurrent replacement. Never take a path or receipt as permission for later work.

## Selection boundary

A trusted standard-library qualification script verifies the explicit bin/python bytes before dispatch, and verifies bin/aitm is the expected regular launcher for this venv. Use an isolated interpreter with site startup and bytecode writes disabled. Recheck in the selected process and confirm its actual executable, version and flags. Avoid ambient imports, startup hooks and cached bytecode. Compare every installed file under aitm_core and aitm_github to the independently pinned wheel members before importing either. Reject unexpected payloads, symlinks, escapes, missing files, unreadable data and changed bytes. Exclude ordinary __pycache__ only when those caches cannot load. Validate import origins for both roots, the CLI module and loaded package modules against the exact site and verified files. Fail closed on shadowing. Require main to explicitly accept draft_issuer, plan_entry_issuer and projection_reader as keyword parameters with None defaults and allow no-argument binding. Variadic kwargs alone never suffice.

Invoke only that verified callable in that same process with fixed argv for one disconnected read, the JSON migrate v0 dry run on planning 1ceffa1bd4215a40455e4c72bb43c75fa1520b32 with planning and trunk refs. No forwarded commands, injections or credentials. Confirm completion and pinned report identity. Run under external network denial in a clean environment. No writes by the selector or native changes. A mismatch exits nonzero with the failing boundary and expected build, without running the read or publishing success. Recheck each invocation.

## Receipt and independence

Return deterministic JSON on stdout after successful verification and read. Bind build, selected location by digest, actual interpreter and launcher digests, package pins, validated imports and interfaces, input and result digest. No secrets or absolute machine paths in public evidence. The caller saves the first receipt without overwrite and compares a fresh second invocation against it. Failure leaves the retained receipt intact. This proves repeatable selection and a disconnected read only. Any later effect needs a fresh check and separate authority.
