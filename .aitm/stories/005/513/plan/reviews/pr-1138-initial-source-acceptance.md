# Independent source acceptance for #513

Grok 4.7 read-only review completed by `2026-12-10T11:30:19Z` in provider session `01a25fb4-d38c-7dc1-936a-21f801e8ddf9`.

Tested merge `5d5f51f21cf07f35dc1c8011905f781b0e96922b` and tree `81e59f8d7bf0be605e849ef9f43d23869b028b33`. [Trusted CI verification](../pr-1138-initial-verifier.json) · [Core results](../pr-1138-initial-core.json)

I'll review the authenticated verifier, Core selection, accepted JIT, and the exact patch against the hosted-walk acceptance criteria, using only read-only file access.

**PASS**

Reviewed tree `81e59f8d7bf0be605e849ef9f43d23869b028b33`, the GitHub merge `5d5f51f21cf07f35dc1c8011905f781b0e96922b` of base `9ec9ba3f97f928785101659cb8e9367b54954fe4` and head `0974ac61d096a96dcbea98c3249a985a4aacc6f7`. The exact patch adds only the C100 witness and its fixture host. No material findings.

The proof is the installed walk `test_installed_configured_hosted_rework_and_closeout`. Each command is a fresh `aitm` subprocess from the non-editable Core wheel, with `c100-fixture` committed in enforce mode and loaded through the installed extension entry point. Git is pinned to file protocol and local bare remotes.

The walk holds the required checkpoints. An absent provider does nothing. The lost draft stays in Plan with one branch send and one draft send and no Dev clock until the same dispatch is read back. The installed interpreter then records the scoped C81 custody handoff. A real pre-push receipt is kept, a stale head is refused with no extra send, and pending, failed, and passing C79 decisions gate Review. The changes review keeps a pending projection and the capsule. Demote is the no-reason C102 edge on the same attempt. A second reviewer passes the revised source, stops the clock, and keeps the original finding. C99 is published through `mutate` under `stories/*/*/c100-fixture/**`, replay does not rewrite it, and stale CI cannot merge. The host checks the published C41 claim against the remote planning revision before the target ref moves. The landed object has the two independently computed parents, and authored sign-off reaches one verified Done for that delivery. Duplicate branch, draft, push, refresh, and merge effects are refused or unchanged.
