# Same-account GitHub qualification implementation plan

**Goal** — Close #675 and #676 with authenticated evidence against disposable GitHub fixtures using the existing `kburson` account.

**Approach** — Push fixture Git content over the existing SSH route. Run the production adapter entry points locally with the current GitHub CLI session supplied explicitly to the qualification process. The session has broad repository and project permissions. An approved exact manifest and the adapter's target checks constrain the qualifying operations to verified sandbox IDs. Keep fixture setup and cleanup outside the test entry points.

[Accepted specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/006/642/design/external-interface-contracts.md) · [REST #675](https://github.com/kburson/aitm/issues/675) · [GraphQL #676](https://github.com/kburson/aitm/issues/676)

## 1. Verify account, cleanup and fixture requirements

- [x] Verify the authenticated CLI identity is `kburson`, the current session can read personal Projects, and the repository remotes use SSH.
- [x] Check the GitHub GraphQL schema for issue-field capability and compare it with the actual probe selections. The field is an account-level issue text field, which differs from a Project board column.
- [x] Verify a signed-in browser cleanup route under `kburson`. The existing CLI grant lacks `delete_repo`, and the observed REST user issue-field list requires an additional scope. The signed-in GitHub browser verified the existing Blocked-By field uses Text. Reuse its definition and write a synthetic value only on the sandbox issue to avoid a disposable account-level field.
- [x] Prepare the exact two-job workflow, small artifact payload, and baseline GraphQL scratch file locally.
- [x] Confirm account, sandbox owner and repo ID in the UI or API before provisioning. Keep the existing production repository and Project 24 outside the write target.

## 2. Provision fixtures separately from both test commands

- [x] Create one private scratch repository with Issues enabled and push only the synthetic fixture content by SSH. Create an isolated nondefault branch for the GraphQL commit and restoration.
- [x] Provision exactly three open synthetic issues in a separate setup operation. Use the GraphQL target issue as the REST advisory so the GraphQL probe still observes exactly three issues. Set the baseline dependency and issue-field text value on that target and record the absent REST issue number.
- [x] Dispatch the two-job workflow and capture exact job, attempt, artifact, repository, branch, field and issue IDs. Bind the artifact and baseline bytes to hashes. Record the exact manifest digests and the authorized write and restoration scope.
- [x] Run both entry points read-only first with the same-user CLI credential passed only in the process environment. Check actual repository identity and baseline values through the adapters.

## 3. Complete and qualify REST and GraphQL independently

- [x] Refresh PRs #773 and #775 from current trunk, preserving existing work. Rerun the fixture contracts against each exact candidate.
- [ ] For REST, extend the existing fake advisory write/readback/restore rehearsal into a live route through the selected transport. Verify exclusive fixture custody or provider-supported conditional writes. Exercise denial safely and verify exact-advisory restoration.
- [x] For GraphQL, verify the exact outer and nested cursors, then run bounded field, dependency and branch mutations. Verify that the original field, dependency and file bytes are restored. The two commits stay on the isolated branch until repository cleanup.
- [ ] Save sanitized receipts and obtain scoped exact-candidate review and CI for the separate trunk PRs. Verify merged trunk CI before moving each issue to Done in Project 24 and planning.

## 4. Clean up and hand off

- [ ] Remove the disposable issue field if created and delete the exact scratch repository through the same-account cleanup route. Read back the account and repository identity and removal. Preserve sanitized evidence in planning.
- [ ] Keep #694 and #695 as independent remaining prerequisites for final phase #696.

## Starting evidence

The existing session authenticated as `kburson` and read Project 24. Its observed OAuth grant includes `repo` and `project`. GitHub exposes issue-field mutations in GraphQL. The REST user issue-field list returned HTTP 403 for this CLI session. The browser path is the first candidate for resolving the account-level field and cleanup permissions while retaining this login.

The private sandbox and three synthetic issues are provisioned. Both preparation PRs were refreshed to the same current trunk base. GraphQL passed its live operation and cleanup checks again on the refreshed head. REST passed six authenticated reads on its refreshed head. The sandbox stays available for the remaining qualification and delivery checks. Its exact admin settings exposed the repository cleanup control.

[Current REST evidence](rest-same-account-evidence.md) · [Current GraphQL evidence](../../676/plan/graphql-same-account-evidence.md)

The REST operator diagnostics now verified both body-only mutation with exact restoration and an authenticated 403 under the sandbox repository's read-only policy. The releasable REST entry point still needs to incorporate and independently verify both checks.
