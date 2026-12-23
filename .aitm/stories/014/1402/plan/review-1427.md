# PR #1427 · Independent off-platform review

December 23, 2026 UTC. [Manual engineering delivery](https://github.com/kburson/aitm/pull/1427) under #1402. Native GitHub review absent. Primary registration unavailable (APR_PRIMARY_AUTHORITY_UNAVAILABLE). Independent private Claude Opus 5.5 sessions, one turn each, no tools. Codex verified CI separately.

## Round 1 · Changes requested

Head 886da3634656455ecec1121598145e2f59a238fc, base trunk c85b47b699c6de4e753e0f6f7f420414354410d9, preview 5a7d487785691054e8ae911e503f1354c210e7e8, tree 1539a91a2288e0430ea3fb00afc4ffaf14a76d1c. [Checks](checks-1427.json) and [trusted verifier](verified-1427.json) passed. Both SAR and XPR requested changes. They could not verify how the installed factory received a plan restriction. The initial CLI probe supplied a preclassified error and exercised the authorized factory, but the packets lacked that probe. SAR identified warning wording differences. XPR identified errors reading and retiring consent, local mode cleanup and header casing.

- SAR packet 687d63c478a40985865594dcdbdd9d9c7ababc33a1de261ee087d9bd7363a8d2. Receipt f5419f4b49c6863c7bfdb37b599b51ee4c51706b123f940b1010ef6a5a919881.
- XPR packet 2b30fd9cd96f32a340bc94b5cdfbb8bc6b81d11a1373b52c44808eebf68f8513. Receipt 19f4660c9f9b6a8d747d112357168bba5c96e465ffad5d8766e30844dbdf6b3c.

Returned to development. Preserve the authorized session boundary and use a read-only response adapter. No ambient credential discovery or new hosted access. Keep a single active route in current.json so changing routes cannot revive an earlier choice. Use full command names to prevent accidental consent through abbreviated flags. The final verifier will pin the independently accepted tree before merge.

## Round 2 · Accepted December 23, 2026 UTC

Independent Claude Opus 5.5 SAR and XPR each accepted bac39014b702f793544881a0f547368323422f72 on trunk c85b47b699c6de4e753e0f6f7f420414354410d9, preview 5627b00a7d00c15ea0bd5e699dff7516e4f237fb, tree 3a8a01941a3748eb0463a6fa29409c231cb6ea7f. Separate private single-turn no-tool sessions assessed the complete diff, design, plan, registration, synthetic CLI harness, prior findings, [authenticated CI](checks-1427-r2.json) and [draft verifier](verified-1427-r2.json). No native approval claimed. Both reviews closed.

- SAR ACCEPT. The session now adapts raw HTTP results and the registered path is demonstrated. The warning covers the target, specific losses and both GitHub alternatives. Packet c6f5f8922aa021bd5858ca3045cf3196d7d7d2608ff07b264fc3ae75f0def763. Receipt 93549f1b1f7e06b4fc015e8a719deba7c187509e4e4654bac5ebd8ac83426a2e.
- XPR ACCEPT. Pending repair on consent I/O errors, local retirement and case-insensitive throttle handling resolved the material findings. Packet 647fa96225e6a1b2e60e6d476f73f4a73633e5c6bc44dec3541f7950dfccde63. Receipt cf247e6e83f7760e28c0f61dcb6afeedf8095ddc9acb4da5871e51c04a27e18f.

Correction. The initial installed harness printed upgrade in its summary without invoking the upgrade, loss or pinned-loss paths. At review time those were unit evidence only. Live wording remains unverified and changed wording holds readiness. The launcher must supply an authorized read session. Other nonblocking limits include possible pending repair on a read-only store, older Core rejection of the new configuration key, test fixture coupling and a single active record that another actor can invalidate. No trial or production authorization.
