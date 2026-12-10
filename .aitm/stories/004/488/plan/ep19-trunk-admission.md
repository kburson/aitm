# EP19 trunk admission

The composed candidate contains the verified integration landings for #61, #59, #60, and #62. Their ordered ancestry and the unchanged trunk prerequisite base are pinned in the [composition receipt](pr-1123-composition.json). The integration owner #62 passed the authenticated composed Core run and independent source re-review. [Composed qualification selection](pr-1126-composed-core-nodes.json) · [Independent review](pr-1126-composed-source-acceptance.md)

The C50 regression contains the bounded stale-lease replay, conflict retention, and recovery checks. The user-directed 400-sync benchmark belongs to #72 as a one-time release qualification. [C50 qualification split](../../../000/60/plan/c50-regression-and-release-benchmark.md)

Trunk admission for PR #1123 requires all 15 recurring qualification nodes on the exact merge candidate, current generic CI, integration cap and coverage floor, a trusted verifier receipt bound to its independently accepted tree, and exact landed parent and tree readback. Verify the authenticated trunk push CI before native closeout.
