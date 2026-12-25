---
story: 1446
level: "xpr"
artifact_path: ".aitm/stories/014/1446/design/launcher.md"
schema: "aitm.review-response/v0"
role: "reviewer"
round: 1
agent: {"provider": "xai", "host": "grok", "model_id": "grok-4.7", "effort": "high"}
reviewer_session: "1446-design-xpr-01"
artifact_digest: "sha256:cc71acc382b8b950c8c1a290e8adf78fd45adebfb3cf135a3027fd753d6c76b0"
finding_ids: []
---
## Decision

accepted

## Original response

**ACCEPT** design `cc71acc382b8b950c8c1a290e8adf78fd45adebfb3cf135a3027fd753d6c76b0`

Independent reviewer Grok 4.7 High. Codex is the author and responder. Design only, round 1.

**Open findings: none.**

The target qualifies one explicit private macOS installation for this adoption rehearsal. A trusted standard-library script checks `bin/python` and the regular `bin/aitm` launcher, then rechecks the executable, version, and flags in an isolated process with site startup and bytecode writes disabled. Before either package is imported, every installed file under `aitm_core` and `aitm_github` is compared with the independently pinned wheel members. Symlinks, escapes, missing files, unreadable data, changed bytes, unexpected payloads, and shadowed imports fail closed. Ordinary `__pycache__` may be ignored only when those caches cannot load. `main` must accept `draft_issuer`, `plan_entry_issuer`, and `projection_reader` as keyword parameters with `None` defaults, including a call with no arguments. Variadic keyword arguments alone fail. That process then runs one fixed disconnected JSON migrate v0 dry run on planning `1ceffa1bd4215a40455e4c72bb43c75fa1520b32` with the planning and trunk refs, under external network denial.

This matches the defect. PATH `0edce47af26f` and reviewed Core 0.1.0 share a version label, while the entry point at `d948ddf54473c4339650adbe1e22c1791306191a` is the one that exposes all three ports. The fixed pins are CPython 3.13.9 macOS arm64 `b64058cfba60c56399509ef923a2b39457c621095583aaff7488c93f1ee9e60a`, the absolute-shebang LF launcher image `f430f746ca3a57eb562d7f2f73e23a18311894235505e17174d7d221b84bc7b4`, Core wheel `8aed8880e9879ef819130774b565ef25183c6476109629dfb9d2766bc86ced14`, and GitHub wheel `a30b5b7c07604f9e558667ff7e0874eb1ebe557d88ef3c0b1e1f4528e36c86fa`. Expected hashes come from those pins, not from the install `RECORD` or from hashing the candidate on first use. A mismatch exits nonzero, names the failing boundary and expected build, and skips the read.

The caller saves the first deterministic receipt and compares a fresh second run. Failure leaves that receipt in place. The receipt binds build, location digest, interpreter and launcher digests, package pins, validated imports and interfaces, and input and result digests, without secrets or absolute machine paths. PATH lookup, global installation, provider connection, authorization, release selection, and adapter choice stay outside this rehearsal. The proof is repeatable selection and one disconnected read. Later work needs a fresh check and its own authority. Replay against source remains required for both wheels. Live stale-build, payload-flip, and zero-send results belong to the later plan and implementation gates.