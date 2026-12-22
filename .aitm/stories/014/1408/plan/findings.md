# #1408 · Controlled cleanup investigation

Codex · 2026-12-22 UTC · [Issue](https://github.com/kburson/aitm/issues/1408) · Trunk 58655ed3b · Planning 9b1f02619 · Research only

**CLI and REST supported in principle. Current authorization insufficient. GraphQL deletion unavailable.** No repository is approved. No credentials changed, no test resources created, no deletion attempted.

## Read-only evidence

GitHub CLI 2.97.0 reports the active owner session lacks delete_repo. The [CLI manual](https://cli.github.com/manual/gh_repo_delete) documents that requirement and the danger of defaulting to the current repository. Require an explicit qualified name. The [REST reference](https://docs.github.com/en/rest/repos/repos#delete-a-repository) requires admin access, delete_repo for this OAuth path or Administration write on selected repositories for a fine-grained token. Prefer a short-lived credential limited to one approved test repository, via private credential handling only. No new GitHub App. Changing credentials needs separate authorization.

Authenticated GraphQL introspection of Mutation.fields(includeDeprecated:true) returned 288 names including createRepository and deleteProjectV2. No deleteRepository. DeleteRepositoryInput returned null. Ordered name list SHA-256 039aad3b620bdddb3d24e41d331b32d44b8af2e843588d93e07b8d71bb33baa6. Repeat discovery before reliance. GraphQL can re-read a node identity. It cannot perform the required deletion in this schema.

A paginated owner-only inventory returned 79 repositories. Kept the inventory private. Disposable language, zero open issues and age are insufficient. An older pilot with no issue history, releases or Actions runs still has two branches. Preserve prior pilot evidence. No existing repository proposed for deletion.

## Decision for #1400 and #1401

1. Before provisioning, agree on a cleanup route and retention policy. For new private fixtures capture creation receipt, purpose, owner ID, immutable repository ID and node ID, full name, creation time, trial story, expiration and associated private Project separately. For older candidates require independent owner classification and provenance. Reject ordinary work, archives, forks, mixed use, protected evidence, dependencies and uncertainty. Never infer eligibility from a pattern.
2. Inventory refs and content, activity, issues, PRs, workflows, releases and evidence obligations. Preserve required evidence outside the target. Present an exact list with full names, IDs, purpose, changes at risk and evidence disposition for explicit owner approval. Empty list means no action. Treat approval as single-use, limited to that snapshot. Any changed row invalidates approval. No implicit consent from this story or a creation grant.
3. Immediately before each future deletion recheck authenticated owner, admin ability, identities by node and name, activity and complete inventory. Deny redirects, missing reads, changed state, expired approval and races. REST addresses a name. A check followed by a request cannot prove identity atomically. Require exclusive control of the name during the window or stop. No wildcard, implicit current directory, unattended batch or blind retry.
4. After an authorized action require a successful response and independent owner-authenticated absence by ID and name, plus a positive access control. A restricted token returning 404 alone is ambiguous. On lost response, stop and reconcile. Retain a private receipt and report exceptions. Clean up the separately approved test Project by its own captured ID. No changes to Project 24 or prior pilots.

[Offline decision experiment](controls.py) ran twice under isolated Python with two synthetic admissions and 15 refusals each. These exercise a single approved row, ordinary and unclassified resources, missing or mismatched approval, duplicate entry, rename, transfer, replacement, changed creation or state, incomplete observations, missing admin and absent exclusivity. Authentication, actual exclusivity, digest construction and deletion remain untested. The experiment cannot dispatch. Default to leaving resources untouched and withholding new hosted trials while cleanup is unresolved.

Two-hour clock ceiling. Partial Actual coverage. Research overlapped housekeeping. Engaged time, idle and billing unknown.

## Agent Cost

| Activity | Cached input | New input | Output | Billed USD |
|---|---:|---:|---:|---:|
| Codex investigation | Unknown | Unknown | Unknown | Unknown |
