---
story: 1446
level: "xpr"
artifact_path: ".aitm/stories/014/1446/plan/launcher.md"
schema: "aitm.review-response/v0"
role: "reviewer"
round: 1
agent: {"provider": "xai", "host": "grok", "model_id": "grok-4.7", "effort": "high"}
reviewer_session: "1446-plan-xpr-01"
artifact_digest: "sha256:023304067de3e879a8a75d89a3d7ea158d6e1025124a1e505ac10b3615946d9a"
finding_ids: ["F1", "F2"]
---
## Decision

revisions-requested

## Original response

**REVISE**

Kind: implementation plan. Digest: `023304067de3e879a8a75d89a3d7ea158d6e1025124a1e505ac10b3615946d9a` (as supplied for the target text; not recomputed). Design cited by the plan: `cc71acc382b8b950c8c1a290e8adf78fd45adebfb3cf135a3027fd753d6c76b0`. Reviewer: Grok 4.7 High, independent. Author and responder: Codex. Base: `d948ddf54473c4339650adbe1e22c1791306191a`. Round 1. No implementation is required to clear this review.

## Open findings

### F1 — Unanchored read oracle
The plan makes success depend on result SHA-256 `b62b790992439f34d69e87793f2ce3e4072d253ec7d987f72e149c65766edcbb`, called the pinned #1445 result. That digest is absent from the design, the story, and the baseline. The plan also leaves out the only approved operation: one in-process disconnected read, fixed argv, JSON migrate v0 dry run on planning `1ceffa1bd4215a40455e4c72bb43c75fa1520b32`, with planning and trunk refs, and with no writes, forwarded commands, injections, or credentials.

Put that invocation and the digest in the same requirement. Cite the evidence that produces the digest (commit, inputs, and prior receipt). If that evidence is for a different command or input, replace the digest.

### F2 — Cache bypass does not hold under the stated flags
The plan runs verified `bin/python` under `-I -S -B` and sets a bytecode cache prefix under `/dev/null` to stop cache reads. On CPython 3.13, `-I` implies `-E` and ignores `PYTHONPYCACHEPREFIX`. `-B` stops bytecode writes and still allows an existing `__pycache__` to load when its header matches.

Require the child to set the cache prefix in-process before either package import, so package-adjacent caches are not consulted. State this comparison rule: ignore ordinary `__pycache__` only after that bypass is active; while a cache can still load, extra or non-regular cache entries fail closed before dispatch.

## Disposition
F1 and F2 are open. Acceptance waits until both are closed in the plan text.

Left closed: stale-before-read proof, disposable payload mutation, receipt preservation, no change to PATH or the user install, no inference of #1402 acceptance, isolated tests before the macOS network-denial rehearsal, keyword-port refusal including variadic-only, symlink interpreter versus linked payloads, stdlib until both packages verify, separate plan and PR XPR gates, the four-hour cap, and SAR distinct from XPR. No other material findings.