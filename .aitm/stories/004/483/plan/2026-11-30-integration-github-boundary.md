# Integration tests and GitHub issue numbering

The owner directed at `2026-11-30T14:18:25.344Z` that automated integration tests must never create live GitHub issues or pull requests. Both kinds of creation consume the repository numbering sequence.

- Exercise local Git operations in disposable repositories and bare remotes. The C64 fixture pushes only to the bare remote inside its temporary directory.
- Exercise the GitHub GraphQL adapter at the transport boundary with synthetic request/response fixtures or a local test server. Validate operation name, variables, response decoding and relevant success, refusal, malformed-response and ambiguous-acknowledgement cases there. All issue-creation and pull-request-creation cases use this simulated transport.
- Use only query operations and read-only credentials for any separately authorized live GitHub contract check. Never validate this rule by trying a create operation against GitHub.

The coordinator inspected the exact EP14 C64 candidate and current trunk test workflows. Core tests have only `contents: read`; repository Python tests have `actions: read` and `contents: read`. Checkout credentials are not persisted by either. No live issue/PR create call was found in the Core and Usage suites or CI verifier tests. The scheduled sweep advisory has issue-write access in a separate operational job that updates an existing advisory. It does not execute pytest or create an issue. The repository's actual delivery PRs are coordinator workflow artifacts.
