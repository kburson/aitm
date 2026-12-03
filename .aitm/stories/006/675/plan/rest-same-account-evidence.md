# Same-account REST evidence

Candidate head `f972cba0e9af3636a00c6ce4a9af95c456b324b1` on trunk base `abea3b3bfd2ea622a0c00f4e7ab3e0c1011d9ee6`. The local targeted suite passed 200 tests. The live adapter proved the exact private repository, pinned workflow attempt, two paginated job responses, ZIP artifact digest and bytes, baseline advisory, and missing-resource outcome using the existing account's CLI session.

Scope digest `fadc25296cb12f74292e4dc1e0676cc42ae6167428f34c258b8d17ba6f579da4`. The current draft entry point reports read qualification only. The same-account operator diagnostics below verify that the live mutation and refusal paths are viable. Integrating them into the releasable qualification command, independent review and signed/trunk CI remain open. [REST preparation PR](https://github.com/kburson/aitm/pull/773)

## Authenticated refusal diagnostic

The existing account was the only collaborator listed on the private scratch repository. The repository had no configured webhooks. An operator preflight temporarily archived the scratch repository and sent a body-only PATCH with identical bytes through the selected GitHub transport. GitHub returned HTTP 403, which the adapter normalized to authorization. The preflight unarchived the repository and verified the issue body and update timestamp were unchanged.

This receipt covers the provider's repository-policy denial while authenticated. The releasable qualification entry point still needs the guarded advisory mutation, exact restoration and denial evidence path. [GitHub archive administration](https://docs.github.com/en/repositories/archiving-a-github-repository/archiving-repositories)

## Reversible advisory diagnostic

A separate same-account diagnostic bound the selected GitHub transport to the exact synthetic issue in the private scratch repository. It checked the baseline body digest `466ea043beb2cdfb4e2f72b0b314379952f1bcad4efad5a6b00d7fc255fe365d` then sent a body-only PATCH, independently read the changed body and preserved fields, restored the exact original bytes, and checked the restored bytes and metadata. The diagnostic used exclusive fixture custody. GitHub's issue PATCH contract provides no conditional-write guarantee, so this is evidence for the exclusive-fixture route.

The release candidate must run this bounded write/readback/restore under explicit apply authorization. It must keep the production target excluded, avoid blind retries, preserve a cleanup hold after uncertain or conflicting readback, and report the archived-fixture HTTP 403 as repository-policy denial. [GitHub REST conditional request guidance](https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api#use-conditional-requests)
