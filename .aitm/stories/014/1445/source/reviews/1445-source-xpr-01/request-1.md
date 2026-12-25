Formal, independent direct Grok 4.7 High XPR of kburson/aitm PR #1450 for story #1445. Round 1. Author/responder Codex. Exact head 17bd2d0e3dc841df8a728096de2474978027ab92 tree a52f7f12bcb637fe1922be7481c127f505f31912 base 4637c7bc4823aa4efb53e85f288c3e26159f8a97. No tools, external access or delegation. Read full diff and evidence below. Check scope, acceptance, implementation correctness, risks, tests and regressions. Give independent verdict in <=400 words, explicit ACCEPT or REVISE with exact head SHA and open findings by ID or explicitly none. Accept only if all material findings resolved. Design bucket label typo clarified by literal pinned Git paths as shown in observations.
STORY
---
schema: "aitm.story/v0"
id: 1445
title: "[Defect] Import the ten blocked legacy story updates without losing evidence"
kind: "defect"
state: "review"
issue: "https://github.com/kburson/aitm/issues/1445"
parent: null
rank: 100
priority: "P0"
children: []
blocking: [1402]
blocked-by: []
created: "2026-12-25T03:12:39Z"
updated: "2026-12-25T04:39:30Z"
last-branch: "planning"
estimate: {"agent-hours": 3, "size": "M"}
origin: "https://github.com/kburson/aitm/issues/1402"
files: {"draft": null, "events": "events.jsonl", "design": ["design/updates.md"], "plan": ["plan/updates.md", "plan/direct-review.md", "plan/delivery-checklist.md"], "attachments": []}
expansions: []
trips: []
---

# [Defect] Import the ten blocked legacy story updates without losing evidence

Blocks #1402 · P0 · Rank 100 · M · Estimate 3 agent-hours

## Failure

The installed v0 dry run at planning `1ceffa1bd` rejects ten `core.story.updated` records on #1238, #1402, #1438–#1442. This prevents cutover prediction. Six are cleanup rank and estimate updates.

## Smallest deliverable

Given the ten pinned inputs, classify only reviewed payloads and provenance. Preserve raw bytes, order and provenance. Map each once during dry run without granting a lifecycle transition or issuing an identity.

## Independent acceptance

Exercise all ten, one malformed variant and an unknown required type. Both invalid cases must still block. Repeated mapping must agree. Compare the full dry run against the baseline. Clear exactly these ten blockers, retain the three #1158 opaque records and preserve all 52 issuance reservations. On the pinned input expect 9,798 mapped events and three opaque records. Zero remote effects.

Attach a failing baseline and passing replay with exact build, pinned inputs, observed effects and measured effort. Start with isolated tests. This defect alone cannot close #1402.

## Stop conditions

Stop on ambiguous meaning or any unrelated mapping change. No historical edits, blanket allowlist, declaration override or migration apply. Stop at four agent-hours per defect including reviews. Report the failing boundary and seek owner direction before expanding scope.

## Review gates

- [x] Grok XPR accepted the exact story design.
- [x] Separate Grok XPR accepted the exact implementation plan before implementation.
- [ ] Grok XPR accepted each PR at its current head before merge. Verify required CI and independent reviews. Renew review after changes.

Advisory consultations do not satisfy these gates. Owner authorized #1445 delivery using [formal direct sessions](plan/direct-review.md). See [delivery record](plan/delivery-checklist.md). No migration apply or cutover.

[Recovery milestones](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1402/plan/2026-12-25-recovery.md)
ACCEPTED DESIGN AND PLAN
# #1445 design for review · Preserve ten historical updates

The v0 importer should recognize ten manual bookkeeping entries as evidence. A successful match means only that the importer can account for that historical line. It gives no authority to change state, start a clock, issue an identity, update a link, estimate or rank, or open a referenced file.

## Boundary and evidence

On trunk 4637c7bc4823aa4efb53e85f288c3e26159f8a97, inventory_v0 reads exact Git blobs and hashes each nonblank line including its terminator. In packages/aitm-core/src/aitm_core/migration/v0.py, _normalize accepts these envelopes and preserves origin and provenance. map_v0 then diverts every unrecognized core type to opaque evidence with a required cutover blocker. The first failure is #1238 line 3. Keep this default.

Use planning 1ceffa1bd4215a40455e4c72bb43c75fa1520b32 as the sole source for the reviewed set. Each path is .aitm/stories/<three-digit thousands bucket>/<story>/events.jsonl. The following SHA-256 values bind the complete original line, including narrative text, actor, timestamp and nested values.

| Story | Line | Meaning | Raw SHA-256 |
|---|---:|---|---|
| 1238 | 3 | SDK scope | e9b092a7cde2bbf4e1bde62c737c8d262dadb39e44c3ddd80b3bb8a16560f4c5 |
| 1402 | 16 | Coordination checkpoint | 1412ddb09c516ce5ce0879c0bd3160e47c80ab0423010c7ced181640e1fea1f0 |
| 1438 | 3 | CLI scope | bc96637a573f18b52550bc1798125b9f1631f9e00cd1b4242eeb53cabc0c5f9d |
| 1439 | 3 | Prerequisite and attachment revision | 59b08ad5c0f997451a2da41f694b2f047e76800d46bfb5181b7e93071b7d22b3 |
| 1440 | 3 | Rank from null | e558cd5891ecc7674e3ff3795ee23aec5aa82383798d12c37ae582051b55d75a |
| 1440 | 11 | Estimate and revision | 8beb0ae606cb7e1d1f007987ddd8496f3d59cff63beb26f66791263d63cb7f72 |
| 1441 | 3 | Rank from null | 625e3046cc06218092a0980de90be119ba496ffd5a080d31fd13a746c451321f |
| 1441 | 8 | Estimate and revision | ba32f9ddcbac0e427343ea6628c970b3970d22d85e0186304007da90ff27c8c0 |
| 1442 | 3 | Rank from null | d8e31077ffb684004d07d4af8ca99ddd04e0a0d70c0af15138a3ce2bccb70e5a |
| 1442 | 8 | Estimate and revision | 0dff68e683fa16fc8391ac23e9ad7dcbd4343e3301ef31792fb53a62f02aa851 |

All ten use v0, core.story.updated, a Codex agent, manual-bootstrap and runtime_transition false. The estimate entries on #1440 and #1441 omit implementation_clock. The other eight carry false. Preserve absence exactly. #1439 describes two attachments and #1438 as a prerequisite. No dependency operation follows. The #1402 checkpoint explicitly retains Dev.

## Decision

Keep the generic type set unchanged. At the classification boundary after normal validation, use a pure predicate of the inventory record for this one type. Require the reviewed path, physical line, matching file and envelope story, raw digest and complete parsed envelope. Bind parsed content independently with a second fingerprint derived from that same pinned line using sorted compact JSON in UTF-8 with ASCII escaping and no nonfinite numbers. This prevents a stale origin attached to modified in-memory data from passing. Derive constants offline during implementation. No runtime Git lookup, user override, current-tip equality or external manifest. Exact occurrences survive unrelated appends. Reformatting, relocation or a new occurrence requires fresh consideration.

On match use the existing known-event path once, retaining the normalized event, path-line-digest identity and path/line ordering. Preserve the original bytes in the immutable source blob, never reconstruct them from JSON. On mismatch retain the same opaque record and required blocker. Earlier invalid input continues to fail at its existing validation boundary. No special case for declarations. No new command, schema, writer or apply operation.

The mapper also feeds migration preview and apply. Keep all independent gates intact. In particular, generic priority inference can read data from any mapped event. None of these ten contains priority. State and issuance depend on other event types. Prove unchanged projections, aliases, links and reservations by comparison, including against refreshed planning. Stop on any unrelated difference or uncertain interpretation.

## Acceptance

On the pin, move exactly ten of 9,801 records from opaque to mapped, yielding 9,798 mapped and only the three #1158 witnesses opaque. Remove only the corresponding ten cutover blockers. Keep all 52 unresolved issuance findings and their reserved keys. Repeat deterministically, refuse malformed and unknown required inputs, and demonstrate zero remote effects. Prediction availability is a separate observation. No migration, historical correction, adoption credit or further story is authorized.
# #1445 implementation plan for review

Design SHA-256 1c7f5f157c5640b6dd054fc60bda641b8b5f65c832748105f818bfe81b6d8f80. Target trunk 4637c7bc4823aa4efb53e85f288c3e26159f8a97. The implementing Codex session owns closure. Count all active effort including reviews against four agent-hours. Log waits separately. Stop on ambiguity, unrelated mapping changes, insufficient budget or scope expansion. Preserve the first failing input, expected and actual result and evidence for owner decision.

1. **Before Develop.** Require independent declared-manual direct Grok 4.7 High XPR acceptance of the exact design and separately of this plan. Follow direct-review.md with user-selected installed harnesses and no legacy tool dependency. Record distinct review IDs, digests, verdicts and closed findings. Renew changed artifacts and update the plan binding if needed. Each review has its own 20 rounds, one initial attempt and at most one recovery. Recheck ownership, dependencies, scope, JIT, tips, planned CI and planning checklist. Run ordinary native delivery admission per docs/ci.md with current planning, retain observations and honor holds. Only after gates pass, isolate a #1445 branch in a new worktree from verified trunk.
2. **Red unit proof.** In packages/aitm-core/tests/unit use the MemoryReader pattern from test_c46_mapping.py. Independently source the ten exact lines from the design pin, verify their hashes and retain original line endings. Use blank preceding lines to preserve positions and minimal matching headers. No live Git or network in tests. Capture the existing ten required refusals against the new expectation. Assert one normalized event per reviewed occurrence, unchanged data, actor, timestamp, provenance including absent keys, identity, raw source digest and path/line order. Repeat with the same inputs.
3. **Negative controls.** Keep a valid envelope with malformed estimate, an unknown core type, changed provenance, an extra priority field, changed raw whitespace, a copied line at a different offset and a stale digest paired with altered parsed data. Require each unsupported occurrence to remain opaque with its own required blocker. A truly invalid envelope still fails validation. A duplicate at a new line cannot consume or duplicate the original match. Compare projected state, priority, kind, relationships and issuance against a control without these updates.
4. **Green implementation.** Restrict production edits to packages/aitm-core/src/aitm_core/migration/v0.py. Derive a private immutable set of reviewed occurrence tuples from the pin, independently checking each against the design. Include path, line, story, raw SHA-256 and whole-envelope SHA-256 over sorted compact JSON with ASCII escapes, UTF-8 encoding and nonfinite values rejected. Fail closed on serialization failure. Check file and envelope story affinity. Consult only for core.story.updated after _normalize and before opaque fallback. Reuse the existing known path once. Leave all other classification, inventory, apply, declarations and CLI behavior alone. Rerun isolated cases, adjacent mapping, migration and reservation coverage and applicable repository checks. No new integration suite.
5. **Disconnected comparison.** Build and install the candidate in isolation. Verify executable, interpreter, imported files and wheel hashes. Deny networking. Run the baseline command from baseline.md twice per tip on the candidate. Compare complete reports and separately compare map_v0 results from both builds on identical inputs. Only the ten reviewed events may move from opaque into ordered events and only their ten blockers may disappear. Compare remaining sequences, stories, links, parentage, aliases and every reservation tuple and predicate result, including the unreserved control. Verify exact source bytes from Git. Expect 9,798 mapped on the pin and 9,821 on the recorded refresh, three #1158 opaque, 52 issuance holds, zero cutover blockers and zero remote effects on each. Refresh planning again and establish a same-tip baseline if advanced. Keep prediction unavailable on undeclared runs. Stop on drift outside this delta. Never apply or cut over.
6. **Delivery.** Retain red and green proof, digests, timings, effects and scope in planning. Open a dedicated PR into trunk without automatic closure. Follow the manual checklist through Test and Review. Validate authenticated CI and trusted verification on the actual candidate and base, independent SAR and other required reviews, plus a separate formal Grok 4.7 High XPR accepting that exact PR head. Resolve findings and renew affected gates after drift. Merge only after verified clearance. Verify landing, signed retrospective, linked PR, Agent Cost table with unknowns where needed, Project and issue reconciliation, native follow-up where applicable and safe branch/worktree housekeeping. Close only #1445. Retain evidence on failure.
PINNED INPUTS
1ceffa1bd4215a40455e4c72bb43c75fa1520b32 824 9801 9788 13 Counter({('unresolved-plan-entry-source', 'issuance'): 52, ('unsupported-required-legacy-event', 'cutover'): 10})
.aitm/stories/011/1158/events.jsonl 1 manual-planning 6c808f50a8d416854fd411be98293e06d3c4ac95b71307d2bc14aa42f5d74106
.aitm/stories/011/1158/events.jsonl 2 manual-planning a5e7305fa8ffdd2e7379168f51a4ae86c5cbd30dc01d2b4ecc6dad83b0413f95
.aitm/stories/011/1158/events.jsonl 3 manual-checkpoint a5aefede508d69c45618cf58186e64932abde3c1acf8e0120bbb6e3aeef67424
.aitm/stories/012/1238/events.jsonl 3 core.story.updated e9b092a7cde2bbf4e1bde62c737c8d262dadb39e44c3ddd80b3bb8a16560f4c5
.aitm/stories/014/1402/events.jsonl 16 core.story.updated 1412ddb09c516ce5ce0879c0bd3160e47c80ab0423010c7ced181640e1fea1f0
.aitm/stories/014/1438/events.jsonl 3 core.story.updated bc96637a573f18b52550bc1798125b9f1631f9e00cd1b4242eeb53cabc0c5f9d
.aitm/stories/014/1439/events.jsonl 3 core.story.updated 59b08ad5c0f997451a2da41f694b2f047e76800d46bfb5181b7e93071b7d22b3
.aitm/stories/014/1440/events.jsonl 3 core.story.updated e558cd5891ecc7674e3ff3795ee23aec5aa82383798d12c37ae582051b55d75a
.aitm/stories/014/1440/events.jsonl 11 core.story.updated 8beb0ae606cb7e1d1f007987ddd8496f3d59cff63beb26f66791263d63cb7f72
.aitm/stories/014/1441/events.jsonl 3 core.story.updated 625e3046cc06218092a0980de90be119ba496ffd5a080d31fd13a746c451321f
.aitm/stories/014/1441/events.jsonl 8 core.story.updated ba32f9ddcbac0e427343ea6628c970b3970d22d85e0186304007da90ff27c8c0
.aitm/stories/014/1442/events.jsonl 3 core.story.updated d8e31077ffb684004d07d4af8ca99ddd04e0a0d70c0af15138a3ce2bccb70e5a
.aitm/stories/014/1442/events.jsonl 8 core.story.updated 0dff68e683fa16fc8391ac23e9ad7dcbd4343e3301ef31792fb53a62f02aa851
52 58a1972b3839f1a94e788d638761c6883fc82884006c0ffc10040d6fd90ad7dd False
FULL PR DIFF
diff --git a/packages/aitm-core/src/aitm_core/migration/v0.py b/packages/aitm-core/src/aitm_core/migration/v0.py
index 7a5fb0684d13ccc4690dc5b5b4cd08fe4735d5a5..2691aee269886f7bad69ef7a5983a05353c124a9 100644
--- a/packages/aitm-core/src/aitm_core/migration/v0.py
+++ b/packages/aitm-core/src/aitm_core/migration/v0.py
@@ -1,5 +1,6 @@
 """Map legacy v0 occurrences without claiming v1 domain or runtime authority."""
 
+import json
 import re
 from collections import defaultdict
 from collections.abc import Iterable
@@ -652,6 +653,108 @@ def _issuance_aliases(
     return tuple(resolved)
 
 
+# Evidence only. Pin planning 1ceffa1bd4215a40455e4c72bb43c75fa1520b32.
+# (path, story, physical line, SHA-256 of raw line, SHA-256 of parsed envelope)
+_REVIEWED_UPDATES = frozenset(
+    (
+        (
+            ".aitm/stories/012/1238/events.jsonl",
+            1238,
+            3,
+            "e9b092a7cde2bbf4e1bde62c737c8d262dadb39e44c3ddd80b3bb8a16560f4c5",
+            "b2ae769b32c410c0b49ee80415bb5ee6f6d0d97fc4197baf979c2c30d3b27216",
+        ),
+        (
+            ".aitm/stories/014/1402/events.jsonl",
+            1402,
+            16,
+            "1412ddb09c516ce5ce0879c0bd3160e47c80ab0423010c7ced181640e1fea1f0",
+            "b25702352583e91f960061b3fde66257ec0a598bcbe3563af281730794d2b56f",
+        ),
+        (
+            ".aitm/stories/014/1438/events.jsonl",
+            1438,
+            3,
+            "bc96637a573f18b52550bc1798125b9f1631f9e00cd1b4242eeb53cabc0c5f9d",
+            "ad1d752be8f7f4108ef86ebc72eea01d7098e82f251771ef8e744afe3c629256",
+        ),
+        (
+            ".aitm/stories/014/1439/events.jsonl",
+            1439,
+            3,
+            "59b08ad5c0f997451a2da41f694b2f047e76800d46bfb5181b7e93071b7d22b3",
+            "b2a01b55d7c2acc6491d22943fc033ba07f8b82cb8cb87123e6f0df8ed010edf",
+        ),
+        (
+            ".aitm/stories/014/1440/events.jsonl",
+            1440,
+            3,
+            "e558cd5891ecc7674e3ff3795ee23aec5aa82383798d12c37ae582051b55d75a",
+            "8cc9b109c24af2fd89f2d9de5e4691a10a59246fb89e242d7a498dbf82ae45c7",
+        ),
+        (
+            ".aitm/stories/014/1440/events.jsonl",
+            1440,
+            11,
+            "8beb0ae606cb7e1d1f007987ddd8496f3d59cff63beb26f66791263d63cb7f72",
+            "2e8d508c724b8ab490218bf3014a4925779cdfeaf102686a1592655ee7162794",
+        ),
+        (
+            ".aitm/stories/014/1441/events.jsonl",
+            1441,
+            3,
+            "625e3046cc06218092a0980de90be119ba496ffd5a080d31fd13a746c451321f",
+            "e34b8bea9e4324281fbc1237c992a1e484429a5a44d706202f4dc9d2bfb34300",
+        ),
+        (
+            ".aitm/stories/014/1441/events.jsonl",
+            1441,
+            8,
+            "ba32f9ddcbac0e427343ea6628c970b3970d22d85e0186304007da90ff27c8c0",
+            "68386477c889c7122496bcde9fd7bc2ff492f1a66948039b8f9f8a873a3e0380",
+        ),
+        (
+            ".aitm/stories/014/1442/events.jsonl",
+            1442,
+            3,
+            "d8e31077ffb684004d07d4af8ca99ddd04e0a0d70c0af15138a3ce2bccb70e5a",
+            "6766d44f72675c995f39efacd770735e35bd8980fdb7aab04586a9461c00aae7",
+        ),
+        (
+            ".aitm/stories/014/1442/events.jsonl",
+            1442,
+            8,
+            "0dff68e683fa16fc8391ac23e9ad7dcbd4343e3301ef31792fb53a62f02aa851",
+            "023049b6c907ec09bcd2d1ba4bafec8e060f882760023ab53628872b65be65ff",
+        ),
+    )
+)
+
+
+def _reviewed_update(record: LegacyRecord) -> bool:
+    origin = record.origin
+    if record.envelope.get("story") != record.file_story:
+        return False
+    # In-memory envelopes can change independently of their original raw digest.
+    try:
+        encoded = json.dumps(
+            record.envelope,
+            sort_keys=True,
+            separators=(",", ":"),
+            ensure_ascii=True,
+            allow_nan=False,
+        ).encode("utf-8")
+    except (TypeError, ValueError, RecursionError):
+        return False
+    return (
+        origin.path,
+        record.file_story,
+        origin.line,
+        origin.raw_digest,
+        sha256(encoded).hexdigest(),
+    ) in _REVIEWED_UPDATES
+
+
 def map_v0(inventory: MigrationInventory) -> MappedRecords:
     """Project known data and report every unsupported required input."""
     blockers = list(inventory.blockers)
@@ -674,7 +777,9 @@ def map_v0(inventory: MigrationInventory) -> MappedRecords:
                 )
             )
             continue
-        if event.event_type not in _RECORDED_CORE_TYPES:
+        if event.event_type not in _RECORDED_CORE_TYPES and not (
+            event.event_type == "core.story.updated" and _reviewed_update(record)
+        ):
             opaque.append(event)
             if event.event_type.startswith("core."):
                 blockers.append(
diff --git a/packages/aitm-core/tests/unit/test_c46_mapping.py b/packages/aitm-core/tests/unit/test_c46_mapping.py
index d513bb9a29d6b800af381310f37f9451e10174b7..e3c91b0d46ffeae46195b25afda527e665cb5db5 100644
--- a/packages/aitm-core/tests/unit/test_c46_mapping.py
+++ b/packages/aitm-core/tests/unit/test_c46_mapping.py
@@ -1,6 +1,7 @@
 """Exercise disputed legacy facts without invoking Git or a network."""
 
 import json
+from hashlib import sha256
 
 import pytest
 
@@ -373,3 +374,135 @@ def test_inventory_refuses_missing_or_nonlinear_legacy_history():
 
     with pytest.raises(ValueError, match="linear history"):
         inventory_v0(TIP, reader=MergeHistory({}))
+
+
+# Exact v0 lines from planning 1ceffa1bd4215a40455e4c72bb43c75fa1520b32.
+_UPDATES = (
+    (
+        ".aitm/stories/012/1238/events.jsonl",
+        3,
+        b'{"v": 0, "ts": "2026-12-24T15:37:24Z", "story": 1238, "type": "core.story.updated", "actor": {"kind": "agent", "harness": "codex"}, "provenance": {"route": "manual-bootstrap", "runtime_transition": false, "implementation_clock": false}, "data": {"issue": "https://github.com/kburson/aitm/issues/1238", "basis": "Owner requested separate SDK and CLI scopes with shared Coast reference and #1238 prerequisite for #1438.", "scope": "SDK and standalone Coast harness"}}\n',
+    ),
+    (
+        ".aitm/stories/014/1402/events.jsonl",
+        16,
+        b'{"v": 0, "ts": "2026-12-24T21:50:03Z", "story": 1402, "type": "core.story.updated", "actor": {"kind": "agent", "harness": "codex"}, "provenance": {"route": "manual-bootstrap", "runtime_transition": false, "implementation_clock": false}, "data": {"basis": "Reconcile nine closed children through #1437 and #1442 offline replay. Retain Dev and all native acceptance gates. No operational authority.", "path": "plan/2026-12-24-1402-resumption.md"}}\n',
+    ),
+    (
+        ".aitm/stories/014/1438/events.jsonl",
+        3,
+        b'{"v": 0, "ts": "2026-12-24T15:37:24Z", "story": 1438, "type": "core.story.updated", "actor": {"kind": "agent", "harness": "codex"}, "provenance": {"route": "manual-bootstrap", "runtime_transition": false, "implementation_clock": false}, "data": {"issue": "https://github.com/kburson/aitm/issues/1438", "basis": "Owner requested separate SDK and CLI scopes with shared Coast reference and #1238 prerequisite for #1438.", "scope": "Installed standard CLI execution and Coast acceptance"}}\n',
+    ),
+    (
+        ".aitm/stories/014/1439/events.jsonl",
+        3,
+        b'{"v": 0, "ts": "2026-12-24T15:45:07Z", "story": 1439, "type": "core.story.updated", "actor": {"kind": "agent", "harness": "codex"}, "provenance": {"route": "manual-bootstrap", "runtime_transition": false, "implementation_clock": false}, "data": {"prerequisite": 1438, "attachments": ["attachments/AITM-Getting-Started.pptx", "attachments/AITM-Coast-Lab.zip"], "revision": "c985f5331f63745772b94caa6915412c30e9d7f7", "basis": "Owner requested #1438 before tutorial delivery and the current presentation and Coast lab as starting materials."}}\n',
+    ),
+    (
+        ".aitm/stories/014/1440/events.jsonl",
+        3,
+        b'{"v": 0, "ts": "2026-12-24T16:21:05Z", "story": 1440, "type": "core.story.updated", "actor": {"kind": "agent", "harness": "codex"}, "provenance": {"route": "manual-bootstrap", "runtime_transition": false, "implementation_clock": false}, "data": {"rank": 337, "from": null, "basis": "Owner approved the cleanup plan and prioritized all three phases ahead of #1402. Stop after #1441 for owner review before any #1442 implementation."}}\n',
+    ),
+    (
+        ".aitm/stories/014/1440/events.jsonl",
+        11,
+        b'{"v": 0, "ts": "2026-12-24T16:57:03Z", "story": 1440, "type": "core.story.updated", "actor": {"kind": "agent", "harness": "codex"}, "provenance": {"route": "manual-bootstrap", "runtime_transition": false}, "data": {"estimate": {"agent-hours": 1, "size": "S", "scope": "one guide insertion with seven verified paths"}, "basis": "Late scope-based effort estimate, never a prior forecast. No training.", "revision": "6fb3d9018b1bfb27c32b715683b2fd0d11de1340"}}\n',
+    ),
+    (
+        ".aitm/stories/014/1441/events.jsonl",
+        3,
+        b'{"v": 0, "ts": "2026-12-24T16:21:05Z", "story": 1441, "type": "core.story.updated", "actor": {"kind": "agent", "harness": "codex"}, "provenance": {"route": "manual-bootstrap", "runtime_transition": false, "implementation_clock": false}, "data": {"rank": 338, "from": null, "basis": "Owner approved the cleanup plan and prioritized all three phases ahead of #1402. Stop after #1441 for owner review before any #1442 implementation."}}\n',
+    ),
+    (
+        ".aitm/stories/014/1441/events.jsonl",
+        8,
+        b'{"v": 0, "ts": "2026-12-24T16:57:03Z", "story": 1441, "type": "core.story.updated", "actor": {"kind": "agent", "harness": "codex"}, "provenance": {"route": "manual-bootstrap", "runtime_transition": false}, "data": {"estimate": {"agent-hours": 3, "size": "M", "scope": "seven-package inventory, permission probes and offline replay"}, "basis": "Late scope-based effort estimate, never a prior forecast. No training.", "revision": "6fb3d9018b1bfb27c32b715683b2fd0d11de1340"}}\n',
+    ),
+    (
+        ".aitm/stories/014/1442/events.jsonl",
+        3,
+        b'{"v": 0, "ts": "2026-12-24T16:21:06Z", "story": 1442, "type": "core.story.updated", "actor": {"kind": "agent", "harness": "codex"}, "provenance": {"route": "manual-bootstrap", "runtime_transition": false, "implementation_clock": false}, "data": {"rank": 339, "from": null, "basis": "Owner approved the cleanup plan and prioritized all three phases ahead of #1402. Stop after #1441 for owner review before any #1442 implementation."}}\n',
+    ),
+    (
+        ".aitm/stories/014/1442/events.jsonl",
+        8,
+        b'{"v": 0, "ts": "2026-12-24T18:06:09Z", "story": 1442, "type": "core.story.updated", "actor": {"kind": "agent", "harness": "codex"}, "provenance": {"route": "manual-bootstrap", "runtime_transition": false, "implementation_clock": false}, "data": {"estimate": {"agent-hours": 3, "size": "M", "scope": "C1 implementation, three offline matrices, independent reviews and reversal"}, "basis": "C1 effort from approved plan before product edits", "revision": "6fb3d9018b1bfb27c32b715683b2fd0d11de1340"}}\n',
+    ),
+)
+
+
+def update_inventory(path, line, raw):
+    story = int(path.split("/")[-2])
+    return inventory(
+        {
+            path.replace("events.jsonl", "story.md"): header(story, "story"),
+            path: b"\n" * (line - 1) + raw,
+        }
+    )
+
+
+@pytest.mark.parametrize(
+    ("path", "line", "raw"),
+    _UPDATES,
+    ids=[f"{p.split('/')[-2]}-{n}" for p, n, _ in _UPDATES],
+)
+def test_reviewed_update_is_evidence_only(path, line, raw):
+    original = update_inventory(path, line, raw)
+    mapped = map_v0(original)
+    assert mapped == map_v0(original)
+    assert not mapped.opaque
+    (event,) = mapped.events
+    row = json.loads(raw)
+    assert event.identity == f"{path}:{line}:{sha256(raw).hexdigest()}"
+    assert event.story == row["story"]
+    assert event.event_type == row["type"]
+    assert event.occurred_at == row["ts"]
+    assert event.actor.model_dump(exclude_none=True) == row["actor"]
+    assert event.data == row["data"]
+    assert event.provenance == row["provenance"]
+    assert mapped.model_copy(update={"events": ()}) == map_v0(
+        update_inventory(path, line, b"")
+    )
+
+
+def test_update_requires_exact_occurrence_and_parsed_content():
+    path, line, raw = _UPDATES[-1]
+    row = json.loads(raw)
+    for change in (
+        {"type": "core.unknown-required"},
+        {"data": {**row["data"], "estimate": False}},
+        {"data": {**row["data"], "priority": "P0"}},
+        {"provenance": {**row["provenance"], "runtime_transition": True}},
+    ):
+        changed = update_inventory(path, line, records({**row, **change}))
+        stale = update_inventory(path, line, raw)
+        stale.records[0].envelope.update(change)
+        for source in (changed, stale):
+            mapped = map_v0(source)
+            assert not mapped.events and len(mapped.opaque) == 1
+            assert [b.code for b in mapped.blockers] == [
+                "unsupported-required-legacy-event"
+            ]
+    for suffix in (raw, b" " + raw):
+        mapped = map_v0(update_inventory(path, line, raw + suffix))
+        assert [e.origin.line for e in mapped.events] == [line]
+        assert [e.origin.line for e in mapped.opaque] == [line + 1]
+        assert [b.code for b in mapped.blockers] == [
+            "unsupported-required-legacy-event"
+        ]
+    assert not map_v0(update_inventory(path, line, b" " + raw)).events
+    invalid = map_v0(update_inventory(path, line, records({**row, "v": True})))
+    assert [b.code for b in invalid.blockers] == ["unresolved-legacy-envelope"]
+
+
+def test_update_with_unserializable_envelope_or_relocated_path_stays_blocked():
+    path, line, raw = _UPDATES[0]
+    stale = update_inventory(path, line, raw)
+    stale.records[0].envelope["extra"] = float("inf")
+    relocated = update_inventory(path.replace("/012/", "/013/"), line, raw)
+    for source in (stale, relocated):
+        mapped = map_v0(source)
+        assert not mapped.events and len(mapped.opaque) == 1
+        assert [b.code for b in mapped.blockers] == [
+            "unsupported-required-legacy-event"
+        ]
UNCHANGED SOURCE CONTEXT
def _actor(value: JsonValue) -> EventActor | None:
    if value is None:
        return None
    if not isinstance(value, dict):
        raise ValueError("unresolved legacy actor")
    actor_kind = value.get("kind")
    if actor_kind not in ("agent", "human", "tool"):
        raise ValueError("unresolved legacy actor kind")
    preferred = _text(value.get("on_behalf_of"))
    alternate = _text(value.get("on-behalf-of"))
    if preferred is not None and alternate is not None and preferred != alternate:
        raise ValueError("conflicting legacy actor aliases")
    return EventActor(
        kind=actor_kind,
        harness=_text(value.get("harness")),
        session=_text(value.get("session")),
        on_behalf_of=preferred or alternate,
    )


def _normalize(record: LegacyRecord) -> MappedLegacyEvent:
    row = record.envelope
    event_type = _text(row.get("type", row.get("event")))
    if (
        event_type in ("manual-planning", "manual-checkpoint")
        and set(row)
        <= {"type", "issue", "from", "to", "at", "parent", "rank", "owner", "evidence"}
        and _id(row.get("issue")) is not None
        and all(_text(row.get(k)) for k in ("from", "to", "at", "evidence"))
    ):
        # Preserve the whole witness as opaque evidence. Never synthesize a transition.
        row = {"v": 0, "story": row["issue"], "ts": row["at"], "data": row}
    timestamp = _text(row.get("ts"))
    data = row.get("data")
    if type(row.get("v")) is not int or row["v"] != 0:
        raise ValueError("unsupported legacy version")
    if event_type is None or timestamp is None or not isinstance(data, dict):
        raise ValueError("unresolved legacy envelope")
    if datetime.fromisoformat(timestamp).utcoffset() is None:
        raise ValueError("legacy occurrence has no time zone")
    source_story = row.get("story")
    story = _id(source_story)
    if story != record.file_story and not (
        source_story is None and event_type.startswith("core.draft.")
    ):
        raise ValueError("unresolved legacy story affinity")

    if (
        event_type.startswith("core.estimate.")
        and data.get("phase") == "parent-plan-decomposition"
    ):
        data = {**data, "phase": "decomposition"}
    if event_type == "core.children.reconciled":
        children = data.get("children")
        if (
            set(data) != {"basis", "children"}
            or not _text(data["basis"])
            or not isinstance(children, list)
            or any(_id(child) is None or child == story for child in children)
            or len(set(children)) != len(children)
        ):
            raise ValueError("invalid child membership snapshot")
    if event_type == "core.children.added" and (
        not isinstance(data.get("children"), list) or not data["children"]
    ):
        raise ValueError("unresolved child membership")
    if event_type == "core.story.graduated":
        raw_origin = _text(data.get("origin_kind"))
        plan_key = _text(data.get("plan_key"))
        if (
            raw_origin
            in {
                "accepted-parent-decomposition",
                "parent-plan",
                "plan-entry",
                "parent-plan-decomposition",
            }
            and plan_key
        ):
            data = {**data, "source_kind": "plan-entry", "plan_key": plan_key}

    identity = _text(row.get("id"))
    if identity is None:
        origin = record.origin
        identity = f"{origin.path}:{origin.line}:{origin.raw_digest}"
    return MappedLegacyEvent(
        identity=identity,
        story=story,
        event_type=event_type,
        occurred_at=timestamp,
        actor=_actor(row.get("actor")),
        origin=record.origin,
        data=data,
        provenance=row.get("provenance"),
    )


def _event_blocker(event: MappedLegacyEvent, code: str) -> MigrationBlocker:
    return MigrationBlocker(

    states = [
        _text(event.data.get("state", event.data.get("to")))
        for event in events
        if event.event_type in {"core.state.entered", "core.lifecycle.transitioned"}
    ]
    last_worktree = _text(fields.get("last-worktree"))
    worktree_id = None
    if last_worktree and (
        PurePosixPath(last_worktree).is_absolute()
        or PureWindowsPath(last_worktree).is_absolute()
    ):
        worktree_id = sha256(
            f"legacy-worktree-v0\0{last_worktree}".encode()
        ).hexdigest()
    priority = next(
        (
            value
            for event in reversed(events)
            if (value := _text(event.data.get("priority")))
        ),
        _text(fields.get("priority")),
    )
    return MappedLegacyStory(
        story=header.story,
        kind=kind,
        current_kind=current_kind,
        state=next(
def map_v0(inventory: MigrationInventory) -> MappedRecords:
    """Project known data and report every unsupported required input."""
    blockers = list(inventory.blockers)
    known = []
    opaque = []
    by_story: dict[int, list[MappedLegacyEvent]] = defaultdict(list)
    headers: dict[int, list[LegacyHeader]] = defaultdict(list)
    for header in inventory.headers:
        headers[header.story].append(header)
    for record in inventory.records:
        try:
            event = _normalize(record)
        except ValueError:
            blockers.append(
                MigrationBlocker(
                    code="unresolved-legacy-envelope",
                    path=record.origin.path,
                    line=record.origin.line,
                    story=record.file_story,
                )
            )
            continue
        if event.event_type not in _RECORDED_CORE_TYPES:
            opaque.append(event)
            if event.event_type.startswith("core."):
                blockers.append(
                    _event_blocker(event, "unsupported-required-legacy-event")
                )
            continue
        known.append(event)

    # The original order is meaningful even when a legacy record is backdated.
    known.sort(key=lambda event: (event.origin.path, event.origin.line))
    opaque.sort(key=lambda event: (event.origin.path, event.origin.line))
    for event in known:
        if event.story is not None:
            by_story[event.story].append(event)
    for story in sorted(by_story.keys() - headers.keys()):
        blockers.append(_event_blocker(by_story[story][0], "missing-legacy-header"))

    stories = []
    selected_headers = []
    for story, candidates in sorted(headers.items()):
        header = candidates[0]
        parent = PurePosixPath(header.path).parent
        if len(candidates) > 1 or any(
            PurePosixPath(event.origin.path).parent != parent
            for event in by_story[story]
        ):
            blockers.append(
                MigrationBlocker(
                    code="ambiguous-legacy-story-path", path=header.path, story=story
                )
            )
            continue
        stories.append(_map_story(header, by_story[story], blockers))
        if _id(header.fields.get("id")) == story:
            selected_headers.append(header)
    dependencies = _links(known, selected_headers, blockers)
    parentage = _parentage(known, selected_headers, blockers)
    issuance_aliases = _issuance_aliases(known, inventory, blockers)
    return MappedRecords(
        stories=tuple(stories),
        events=tuple(known),
        dependencies=dependencies,
        parentage=parentage,
        issuance_aliases=issuance_aliases,
        opaque=tuple(opaque),
        blockers=tuple(blockers),
    )


def entry_reserved(mapped: MappedRecords, parent: int, key: str) -> bool:
    """Historic issue identities cannot be reissued as fresh plan entries."""
    for event in mapped.events:
        if (
            event.event_type != "core.story.graduated"
            or event.data.get("source_kind") != "plan-entry"
        ):
            continue
        observed = _text(event.data.get("plan_key"))
        if observed is not None and observed != key:
            continue
        path = _text(event.data.get("from"))
        owner = _PLAN_PATH.fullmatch(path) if path else None
        # Unknown ownership blocks the same key everywhere, never an inferred alias.
        if owner is None or int(owner[1]) == parent:
            return True
    return False
LOCAL AND HOSTED TEST RESULTS
# #1445 · Delivery record

Codex implements and owns closure. Standalone P0 with no prerequisites. Attempt 1 targets trunk 4637c7bc4823aa4efb53e85f288c3e26159f8a97. Ordinary native admission reported no holds, queue or infrastructure issues. See [admission](admission.json) and [baseline](baseline.txt). Use the ordinary authenticated PR gate, signed evidence verifier, Core CI, isolated regression tests and disconnected wheel comparison.

Owner adopted [formal direct review](direct-review.md) for [design](../design/updates.md), [plan](updates.md) and source. Reviewer is separately selected for each session. Grok 4.7 High XPR required on all three. Codex responds. No advisory credit.

Grok 4.7 High [design XPR](../design/reviews/1445-design-xpr-01/reviewer-response-1.md) accepted round 1 with no findings. Core replay and policy validation passed with design declared-manual sha256:1c7f5f157c5640b6dd054fc60bda641b8b5f65c832748105f818bfe81b6d8f80. No native protocol receipt claimed.

Grok 4.7 High [plan XPR](reviews/1445-plan-xpr-01/reviewer-response-1.md) accepted round 1 with no findings. Core replay and policy validation passed with plan declared-manual sha256:e551e166bf0a3c24fced03bc9d4ad309f12689afbc36e738bd3fcc81cd488ccb. No native protocol receipt claimed.

## Candidate 17bd2d0e3dc841df8a728096de2474978027ab92

JIT clarification. The design's bucket label “thousands” is a typo. Each reviewed path is the literal Git path in the signed-off request's observations (012 and 014). No bucket inference or change to the ten bound occurrences. Document acceptances d0209a2fa and 3a57af19a preceded implementation.

[Red unit proof](evidence/red.txt) on 4637c7bc4823aa4efb53e85f288c3e26159f8a97. All ten positives and the duplicate control failed as expected before the fix. The final mapping file passed 24 tests, the locked Core unit suite passed 5,319. Ruff format and lint passed on both files. [Installed replay](evidence/replay.txt) lists input, baseline and candidate output digests, counts and wheel hash. Columns after old/new are stories, inputs, mapped, opaque, blockers and reserved. Candidate CLI ran twice per tip, identical JSON. Both installations used isolated Python 3.13.9 with network denied and no publication. Candidate files matched wheel and changed module matched candidate Git. Old Core wheel SHA-256 628890138a7141997c784486cb342ad4129e1a49026aae8b99549d7f1306154d.

For each tip run the installed console script with --json migrate v0 --dry-run --tip TIP --planning-branch planning --default-branch trunk. Compare every output field and ordered map_v0 models after moving just the ten reviewed events, removing their required blockers and updating counts. Check source bytes and all 52 reservation predicates and a free key. Prediction remains unavailable without declaration. Zero remote effects from replay. No apply.

## Test

[PR #1450](https://github.com/kburson/aitm/pull/1450) read back against the declared base with candidate 17bd2d0e3dc841df8a728096de2474978027ab92. Clean source. 15 adjacent integration checks passed across test_v0_cutover, test_c46 and test_review_import. No new integration tests.

## Independent review

All 29 applicable jobs passed and five publication or downstream jobs were skipped. [Core](https://github.com/kburson/aitm/actions/runs/51723875690) and [signed CI](https://github.com/kburson/aitm/actions/runs/51723875671) passed. Trusted trunk verifier passed on the exact head and base. Fourth installed comparison against 51486a8a6 preserved the same delta after the Test checkpoint. The SAR record is separate from independent XPR.
e1cd9037ff8bfcc7fe18cee6fccb0741fd5eb3018f8e78dae1286b56e0364f5c  1ceffa1bd4215a40455e4c72bb43c75fa1520b32.json
1ceffa1bd4215a40455e4c72bb43c75fa1520b32 old 824 9801 9788 13 62 52
b62b790992439f34d69e87793f2ce3e4072d253ec7d987f72e149c65766edcbb  1ceffa1bd4215a40455e4c72bb43c75fa1520b32.new
verified 291 files, wheel 8aed8880e9879ef819130774b565ef25183c6476109629dfb9d2766bc86ced14
1ceffa1bd4215a40455e4c72bb43c75fa1520b32 new 824 9801 9798 3 52 52
PASS full reports and mapper equality after exact delta, no cutover blockers, 52 reservations, unrelated key free
12a0f800aad524d747bef1b73bfc37b8814a9d50ddcb14841948179ccc37fb3c  2af5e83ba22aa8a71fa0b38cc234918b603f328b.json
2af5e83ba22aa8a71fa0b38cc234918b603f328b old 829 9824 9811 13 62 52
4e0d86fa42d70b561d5a5a77b62046da2866f1f76a737c00490ca7d03509d8e5  2af5e83ba22aa8a71fa0b38cc234918b603f328b.new
verified 291 files, wheel 8aed8880e9879ef819130774b565ef25183c6476109629dfb9d2766bc86ced14
2af5e83ba22aa8a71fa0b38cc234918b603f328b new 829 9824 9821 3 52 52
PASS full reports and mapper equality after exact delta, no cutover blockers, 52 reservations, unrelated key free
cc5886650eff8aa70930b23590a291308460d19a8a73290778c0db34584e2d23  ec7db38f94736af1634d3607d271c0ee8fa9185a.json
ec7db38f94736af1634d3607d271c0ee8fa9185a old 829 9826 9813 13 62 52
c4ef20b41e8c06b10927b077e9fec3c37e8952e10af9bc5fbdab1bb987cf4633  ec7db38f94736af1634d3607d271c0ee8fa9185a.new
verified 291 files, wheel 8aed8880e9879ef819130774b565ef25183c6476109629dfb9d2766bc86ced14
ec7db38f94736af1634d3607d271c0ee8fa9185a new 829 9826 9823 3 52 52
PASS full reports and mapper equality after exact delta, no cutover blockers, 52 reservations, unrelated key free
3ac7c60589ff29c4c573a7e0333a552b6acecfbb9a04ff4cfa3fc02ff92c7155  51486a8a6cb86b38674fece5f752f398cc07589b.json
51486a8a6cb86b38674fece5f752f398cc07589b old 829 9827 9814 13 62 52
ff22deb622894b640ddf68ca350a72ec8d07f7f9efe9e28d70c1993a956f8206  51486a8a6cb86b38674fece5f752f398cc07589b.new
verified 291 files, wheel 8aed8880e9879ef819130774b565ef25183c6476109629dfb9d2766bc86ced14
51486a8a6cb86b38674fece5f752f398cc07589b new 829 9827 9824 3 52 52
PASS full reports and mapper equality after exact delta, no cutover blockers, 52 reservations, unrelated key free
[{"link":"https://github.com/kburson/aitm/actions/runs/51723875690/job/159903273168","name":"Core Python","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51723875671/job/159898023924","name":"aitm-ci","state":"SUCCESS","workflow":"CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51723875671/job/159897920815","name":"collect-evidence","state":"SUCCESS","workflow":"CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51723875678/job/159897863127","name":"Integration cap and #1045 coverage floor","state":"SUCCESS","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51723875678/job/159897865841","name":"Build and archive the HTML coverage report","state":"SKIPPED","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51723875678/job/159897865264","name":"Refresh GitHub Pages","state":"SKIPPED","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51723875690/job/159897637199","name":"Core wheel / Core wheel qualification","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51723875690/job/159896925680","name":"Core tests (git-2)","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51723875690/job/159896925646","name":"Core Linux containment","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51723875690/job/159896925654","name":"Core tests (git-3)","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51723875690/job/159896925636","name":"Core tests (git-4)","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51723875690/job/159896925594","name":"Core tests (git-1)","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51723875690/job/159896925589","name":"Core tests (unit)","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51723875688/job/159896887008","name":"Publish verified Core release","state":"SKIPPED","workflow":"Core release"},{"link":"https://github.com/kburson/aitm/actions/runs/51723875690/job/159896839958","name":"Core wheel / Core installed wheel (linux)","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51723875658/job/159896758686","name":"Core release checker fixtures","state":"SUCCESS","workflow":"Verify published Core"},{"link":"https://github.com/kburson/aitm/actions/runs/51723875690/job/159896759747","name":"Core wheel / Core wheel artifact","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51723875719/job/159896758733","name":"agent-cost","state":"SUCCESS","workflow":"Private Agent Cost"},{"link":"https://github.com/kburson/aitm/actions/runs/51723875688/job/159896759742","name":"Core release candidate","state":"SUCCESS","workflow":"Core release"},{"link":"https://github.com/kburson/aitm/actions/runs/51723875690/job/159896759465","name":"Core test plan","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51723875671/job/159896759481","name":"quality","state":"SUCCESS","workflow":"CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51723875671/job/159896759087","name":"file-checks","state":"SUCCESS","workflow":"CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51723875678/job/159896759014","name":"Measure core coverage","state":"SUCCESS","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51723875678/job/159896758626","name":"Collect full test inventory (linux)","state":"SUCCESS","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51723875671/job/159896759557","name":"python","state":"SUCCESS","workflow":"CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51723875678/job/159896758941","name":"Measure usage coverage","state":"SUCCESS","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51723875678/job/159896759003","name":"Measure tooling coverage","state":"SUCCESS","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51723875671/job/159896759510","name":"python-base","state":"SUCCESS","workflow":"CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51723875673/job/159896758706","name":"viewer","state":"SUCCESS","workflow":"Private viewer"},{"link":"https://github.com/kburson/aitm/actions/runs/51723875668/job/159896758552","name":"history","state":"SUCCESS","workflow":"Private history"},{"link":"https://github.com/kburson/aitm/actions/runs/51723875677/job/159896758803","name":"tia","state":"SUCCESS","workflow":"Private TIA"},{"link":"https://github.com/kburson/aitm/actions/runs/51723875675/job/159896758640","name":"github-provider","state":"SUCCESS","workflow":"Private GitHub provider"},{"link":"https://github.com/kburson/aitm/actions/runs/51723875658/job/159896761166","name":"Core hosted published-wheel qualification","state":"SKIPPED","workflow":"Verify published Core"},{"link":"https://github.com/kburson/aitm/actions/runs/51723875658/job/159896760277","name":"Core released wheel (${{ matrix.host }})","state":"SKIPPED","workflow":"Verify published Core"}]
CI verifier SHA256
f03d619303b72270b626ac5c1ed1af96fd80db1e930e4a72cfd547867babc4b5  verified.json
END PR #1450
