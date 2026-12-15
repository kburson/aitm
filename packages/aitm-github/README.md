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

## Private host qualification in 0.2.0

For an original 0.1.0 legacy receipt, also pass `expected_version="0.1.0"` to the verifier. Keep the original wheel and source pins.

The host is a trusted coordinator integration for disposable, private GitHub.com fixtures. Import and discovery perform no I/O. The coordinator supplies a Scope with independently approved repository name and numeric ID, Project number and node ID, actor and six field IDs. Only names matching the `aitm-m2-524-` test prefix qualify. Use a separate credential context restricted to the fixture.

```python
from aitm_github.host import Host, configured
from aitm_github.githost import GitHub

host = Host(scope, exchange, claim)
host.check()
with configured(GitHub(host)) as provider:
    target = provider.default_branch(scope.repository)
    observation = provider.fetch_candidate(target)
```

Both enabled Core factories resolve the contextual instance. The coordinator owns authentication, fixed API origin, timeouts and response limits. Its exchange(method, relative_path, json_or_none) returns decoded data or raises Failure(status, normalized_retry_headers). The trusted claim(key, request_digest) must authorize only an approved effect and durably consume it once before returning True. Persist across crashes. Reconcile uncertain outcomes by exact reads. Respect retry delays. Never resend using a fresh key to resolve uncertainty.

Identity recovery requires a unique issue marker and actor. Project writes require a published owner plan and observed snapshot at each stage. Only one writer may operate on these fields. A concurrent manual edit can race the final read because GitHub offers no atomic conditional field write. Stop on conflict. Protection reports manual whenever bypass, layering or plan support is uncertain.

The coordinator pins Binding and Check separately and supplies authenticated job log evidence. When GitHub clears the Actions PR list after landing, pass the previously verified ReviewResult from trusted storage as `prior` to bind. Fresh workflow, job, check, merge parents, tree and tips must still agree. Missing, ambiguous or expired evidence cannot qualify. Only the controlled two-parent fixture is covered.

Broker proposals model changes in memory. There is no governed write registration, token fallback, production Project synchronization, public release or automatic protection setup. Activation requires M3 and #1176.

The coordinator discovers the Project by owner login and number and pins its title, node ID and field IDs before passing Scope. An unbound factory raises typed Unavailable("host-unbound"). For edge mutations inspect EdgeResult.status and retry_after. Unknown coverage represents unavailable cost. Recovery in broker.recover requires a trusted fixture with the observed numeric PR ID and original proposal marker. It only observes the exact pinned PR and matching refs. A missing API route or ambiguous listing leaves a hold. The live coordinator draft uses a separately pinned fixture marker. No Core ordered authorization is issued. Calling dispatch without qualification raises Unavailable because the Core dispatch protocol has no refusal return type.
