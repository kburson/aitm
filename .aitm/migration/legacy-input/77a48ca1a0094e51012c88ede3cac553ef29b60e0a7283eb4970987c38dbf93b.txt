# Repository-specific hosting investigation

December 13, 2026. Research only. No provisioning, publication, DNS changes, installations or provider grants. The local viewer and private CI builds are the delivery target. A future GitHub Pages test must preserve the existing coverage site and use safe synthetic content in a separate path.

## Recommendation

Keep interactions such as filtering, navigation and flow analysis in the browser. If remote access becomes useful, pilot one application for kburson/aitm with a synthetic fixture and a small named audience. [Workers Static Assets](https://developers.cloudflare.com/workers/static-assets/) can serve the HTML, JS, CSS and approved snapshot together. This requires no new source database, server-side GitHub access, scheduled job or credential in the browser. Use an immutable digest-qualified data path for each build and check that the shell and data agree before rendering. Retain the previous version for recovery.

A public repository does not make every planning record suitable for a dashboard. Before uploading anything review the exact allowlist, audience, fixed artifact digest, cost ceiling, retention and rollback owner. The [workers.dev guidance](https://developers.cloudflare.com/workers/configuration/routing/workers-dev/) documents the public default and Access options for production and preview URLs. Require identity-based access covering all routes before any private test. Verify anonymous denial and named-user access for direct asset paths, preview URLs and alternate origins. Avoid a public fallback. A [custom domain with Access](https://developers.cloudflare.com/cloudflare-one/access-controls/applications/http-apps/self-hosted-public-app/) adds DNS and administrative dependencies.

Prefer a manually supplied synthetic artifact for the first authorized service test. Revisit [repository integration](https://developers.cloudflare.com/workers/ci-cd/builds/git-integration/github-integration/) only if repeated refresh is justified and repository-specific grants can be verified. No live GitHub writes, provider tokens, conversation launch or model requests. If future scenarios require server-side interactivity, first specify a concrete operation and its authorization, data handling and failure semantics. Keep local mode fully usable if hosting is never needed.

After #258 and the separate board qualifications, ask whether any public distribution is warranted in the master plan. Treat #260 as optional and last.
