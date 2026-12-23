# PR #1427 · Independent off-platform review

December 23, 2026 UTC. [Manual engineering delivery](https://github.com/kburson/aitm/pull/1427) under #1402. Native GitHub review absent. Primary registration unavailable (APR_PRIMARY_AUTHORITY_UNAVAILABLE). Independent private Claude Opus 5.5 sessions, one turn each, no tools. Codex verified CI separately.

## Round 1 · Changes requested

Head 886da3634656455ecec1121598145e2f59a238fc, base trunk c85b47b699c6de4e753e0f6f7f420414354410d9, preview 5a7d487785691054e8ae911e503f1354c210e7e8, tree 1539a91a2288e0430ea3fb00afc4ffaf14a76d1c. [Checks](checks-1427.json) and [trusted verifier](verified-1427.json) passed. Both SAR and XPR requested changes. They could not verify how the installed factory received a plan restriction. The initial CLI probe supplied a preclassified error and exercised the authorized factory, but the packets lacked that probe. SAR identified warning wording differences. XPR identified errors reading and retiring consent, local mode cleanup and header casing.

- SAR packet 687d63c478a40985865594dcdbdd9d9c7ababc33a1de261ee087d9bd7363a8d2. Receipt f5419f4b49c6863c7bfdb37b599b51ee4c51706b123f940b1010ef6a5a919881.
- XPR packet 2b30fd9cd96f32a340bc94b5cdfbb8bc6b81d11a1373b52c44808eebf68f8513. Receipt 19f4660c9f9b6a8d747d112357168bba5c96e465ffad5d8766e30844dbdf6b3c.

Returned to development. Preserve the authorized session boundary and use a read-only response adapter. No ambient credential discovery or new hosted access. Keep a single active route in current.json so changing routes cannot revive an earlier choice. Use full command names to prevent accidental consent through abbreviated flags. The final verifier will pin the independently accepted tree before merge.
