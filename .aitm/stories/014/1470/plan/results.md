# #1470 · Description repair and data reconciliation

The candidate restores the statement and scope that the legacy importer otherwise omits. The installed description guard changed from blocked to pass. The recovered fields match the approved design decision and existing evidence bullets exactly as specified by the #1470 design. The repair leaves the original file bytes in sequence. Reapplying it produces no further change. No review body, event, identity, estimate, relationship, workflow state or PR reference was edited. The tests exercise installed functions in isolation on private copies. They give no migration or closure credit.

## Exact artifact

Input is the legacy story from planning 6eca82726d3ab6422e9e903e942c138a10e5b204. The sole proposed correction to #1458 is this diff, SHA256 4b5ff31dd08d1ebcd39001ef1d5afee9f6a4c2dc5233324e67b2b2da04295827. File hashes are in the transcript.

```diff
--- a/.aitm/stories/014/1458/story.md
+++ b/.aitm/stories/014/1458/story.md
@@ -25,6 +25,14 @@
 Parent #1455 · Rank 30 · P1 · 3 h upper estimate
 
 [Design](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1455/design/delivery.md) · [Plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1455/plan/delivery.md)
+
+As the owner
+I want one verified migration of the existing planning history
+So that I can switch compatible tracking to that store and close only #1458 after proof.
+
+## Scope
+
+Demonstrate the remaining installed workflow and closeout on isolated copies. Resolve any missing evidence before leaving Plan. Under separate approval, verify backups and writer isolation, migrate once and compare the actual store with the predicted history, relationships and reservations. Verify compatible tracking and independent readback, then reconcile closeout records. Keep #1459 blocked until delivery is verified.
 
 ## Tracking correction · 27 December 2026
 
```

## Disconnected validation

After correcting a missing story-number argument in the private test driver, two independent network-denied runs on fresh file-only clones produced identical output. Each used installed Core from the retained #1467 rehearsal and a test-only declaration context. The test parent b0d396fc adds the retained evidence index to the planning input. Before updating the index, the installed identity check rejected the changed story. The only other private change bound the test index to the new story digest. Reconciliation also rejected the old index against the corrected inventory and accepted the updated one, including both historical deliveries and unchanged design and plan reviews. Never publish this index or reuse a copy's authority. Future migration requires a fresh index for its exact inputs.

```text
before abc71eee9a24f2b51fe72fe3641081b0b3966219e3964378a9eb3527aa4c2255 parser absent, retained copy description guard blocked
design 21475effcca6d41e48ba380c994a716997ab654a3cc5f6cead28ab01dd7db884
plan 786c68fe3eacf7a8bf05f0580316425e5933577ed65b59a0e3f8822781f3fe12
candidate e561ecccb64dd85c192a80af240aef570ba55f9b3e04c4bfd3d0ccd4a1a65db9 idempotent, original bytes preserved, header and PR links intact
mapping b0d396fca56068897e01b646185bc6f66af180a2 837 161
description blocked refinement phase='refine' basis='effort' agent_hours=3.0 size='M' priority='P1' source=None rationale=None links parent=1455 children=() blocked_by=(1456, 1457) blocking=(1459,)
Plan pass child-readiness-inapplicable blocked accepted-plan-source-drifted
pre-repin control rejected selected legacy identity or state disagrees with inventory
mapping 4adf9803568c6bac0ed5cba2a1e32e5b7cfc165d 837 161
stale index rejected selected legacy identity or state disagrees with inventory
description pass refinement phase='refine' basis='effort' agent_hours=3.0 size='M' priority='P1' source=None rationale=None links parent=1455 children=() blocked_by=(1456, 1457) blocking=(1459,)
four exact values match, description digest b52ab4e404574d9ac7a7c71d3bfe22dc513b36966c5c6f8e2dd09164d3113548
Plan pass child-readiness-inapplicable blocked accepted-plan-source-drifted
prior copy only
Plan pass child-readiness-inapplicable pass accepted-pickup-basis-current
retained preparation qualified-transition-preparation-unavailable no new preparation
```

## Limits and outstanding data

At fd23641b40399bbb715bbb82615925277e1f030b the child contains section 30 of the original #1455 plan verbatim. The 1,568-byte section body hashes to e3efb665116be2f3fd019dbc8782c53bb1da76a8e1aa26bb56d00b9b3580eba0. That establishes historical scope. The original graduation recorded parent, kind and issue only. The importer maps this to draft. No evidenced plan-entry key or delivery ref can be recovered from the section number. The earlier migrated #1455 lacks a native accepted plan. An isolated test of the installed parent prerequisite returned “The exact accepted parent plan is unavailable.” No target backfill was attempted.

Both the original and corrected imports stay in Plan. The evidence importer wraps the reviewed plan without a source field. The earlier copy alone has generation 2 bound to its own code commit and tree after separate review, with unchanged plan body. Its two Plan checks passed. Its earlier promotion 4de36f26378b4f06a15caee5c14d449c stopped at preparation with no pending effects. No new preparation call or transition was made. The copy's source and acceptance cannot be transferred to a future installation. No actual delivery target or production source was assigned. The description correction resolves the reproduced formatting defect. Source qualification, target availability and the missing preparation service remain distinct limits. Keep #1470 open pending delivery and disposition of these limits. Keep #1458 paused.
