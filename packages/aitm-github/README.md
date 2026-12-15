# GitHub provider

Install the approved private Core 0.1 wheel and the separately verified aitm-github wheel in the same Python 3.13 environment. Enable `github` under Core's `extensions.enabled`. The installed `github doctor` command reports the selected capability. The Python API is available separately to trusted callers. Installation conveys no live authority.

## Legacy source v1

The public reader only issues anonymous HTTPS GET requests to api.github.com for kburson/ai-task-manager (1229884288). It verifies identity before inventory. It uses [issue](https://docs.github.com/en/rest/issues/issues) and [comment](https://docs.github.com/en/rest/issues/comments) responses with media type `application/vnd.github.raw+json`. No redirect is followed. M7 selects explicit issue inventories. Enumerating the whole repository is outside this contract.

```python
from aitm_github.source import NAME, REPO_ID, Predicate, Reader, Selection

scope = Selection(NAME, REPO_ID, (2171,), "2026-12-15T03:50:00Z",
                  Predicate("timing-log", contains=("Timing Log",)), page_size=1)
result = Reader(scope).collect()
```

`aitm.github.source/v1` selects a tuple of 1–10 unique positive issue numbers, UTC cutoff in whole seconds ending in Z, page size and per-issue comment limit (1–100), actor inclusion flag and predicate. Predicate v1 has a lowercase slug ID, optional inclusive start/end UTC bounded by cutoff, actor IDs, literal UTF-8 prefixes and substrings. Each tuple holds up to 16 alternatives. At least one body literal is required. Each is 1–256 bytes. Combine alternatives with OR and nonempty classes with AND. Null bodies never match. Only requested actors appear in output.

Read one inventory entry and then its ordered comment pages. Use `read()` and pass each single-use `more` cursor back to the same instance, or use `collect()` on a fresh reader. A fresh process cannot resume another scan. Honor retry_after seconds before starting a new acquisition. Unavailable means no admitted scan. Incomplete means exhaustion is unproved. Only complete permits an empty interpretation. Keep already returned page records separately. Activity after cutoff flags current bytes and does not reconstruct historical edits. A changing list may drift, even with count and page checks.

Ordered record fields are kind, repository_id, issue_id, number, url, created_at, updated_at, after_cutoff, present, body_sha256. Issues append title, labels in source order, state, state_reason and closed_at. Comments append comment_id. Optional actor_id is last. Bodies are exact decoded UTF-8 including newlines. Null yields absent and a null digest. Empty is present. SHA-256 is lowercase hex over body bytes, exact response bytes for pages, or RFC 8785 JSON for record metadata, predicate, selection manifest and receipt. The selection includes both field orders. Page zero is issue metadata, with PR exclusions. Subsequent pages count in-cutoff comments evaluated and selected separately.

`Reader(scope).receipt(source_revision, wheel_sha256, source_tree)` requires a complete scan with a match. The sanitized `aitm.github.receipt/v1` binds acquisition time, scope, hashes, locators, IDs and coverage. M7 must independently authenticate the published canonical receipt digest, verify the actual wheel and source pins, and call `verify_receipt(proof, trusted_sha256, scope, source_revision, wheel_sha256, source_tree)`. Preserve selected records and bytes under M7's own storage policy for exact replay. The capability receipt cannot reconstruct discarded content. No PRs, other comments, approvals or edit history are admitted.

The receipt header records schema, capability, version, source_revision, source_tree, wheel_sha256, selection, request_sha256, repository_sha256, UTC acquired_at, cutoff_rule, status, covered, unsupported and replay. Each ordered page binds path, number, issue_id, page, response_sha256, predicate_id, version, predicate_sha256, evaluated, selected, excluded_pr, rows, post_cutoff, expected_comments and ordered record_digests. Records bind kind, issue_id, id, url, body_sha256, record_sha256 and after_cutoff. Reason codes distinguish permission, rate-limit, missing, redirect, transport, identity, invalid-page and cursor. Start a fresh acquisition after interruption.
