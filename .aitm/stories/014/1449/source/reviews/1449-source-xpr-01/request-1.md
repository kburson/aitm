Formal direct independent Grok 4.7 High XPR of kburson/aitm PR #1454 for #1449. Author and responder Codex. Round 1. Review exact passing head 3112184371a3b945c7c8c454237b5d9c4359fb5e tree d6e795705aeca07f2cc73bc2338376b32dabf055 base 015952247f60df364ec27e60d2c59425c1088642. Explicitly assess the CI workflow change and state your disposition on routing only this new test file to the current Core lane. Legacy Core at ad86ece8 has no projection_recovery module. Trusted verifier needs the independently reviewed tree and runs after the verdict. Assess full diff for correctness, scope, regressions, tests and conformance to both accepted artifacts. No tools, delegation or external access. Answer under 400 words, explicit ACCEPT or REVISE naming exact head and tree, findings with IDs or explicitly none. Accept only if all material issues resolved. Confirm last packet sentinel to establish completeness.
STORY
---
schema: "aitm.story/v0"
id: 1449
title: "[Defect] Recover one interrupted Project field repair without a duplicate write"
kind: "defect"
state: "review"
issue: "https://github.com/kburson/aitm/issues/1449"
parent: null
rank: 140
priority: "P0"
children: []
blocking: [1402]
blocked-by: []
created: "2026-12-25T03:12:51Z"
updated: "2026-12-25T08:35:45Z"
last-branch: "planning"
estimate: {"agent-hours": 4, "size": "M"}
origin: "https://github.com/kburson/aitm/issues/1402"
files: {"draft": null, "events": "events.jsonl", "design": ["design/repair.md"], "plan": ["plan/repair.md", "plan/direct-review.md", "plan/delivery-checklist.md"], "attachments": []}
expansions: []
trips: []
---

# [Defect] Recover one interrupted Project field repair without a duplicate write

Blocks #1402 · P0 · Rank 140 · M · Estimate 4 agent-hours

## Failure

The #1437 fixture began with matching fields. The live observer holds when repair is required. An interrupted repair has no demonstrated end-to-end recovery through that path.

## Smallest deliverable

For one synthetic Status mismatch under the bounded pilot single-writer rule, derive the intended value from published native evidence. Check the prior value, exact grant and other writers before a single claimed effect. Verify independently afterward and again after publication. Use #1437’s published child fixture with a deliberate prior Status mismatch and the same claim and observation conventions as issuance. Reuse the separate reader for verification. Receipt issuance remains outside this repair.

## Independent acceptance

In isolation, prove zero sends for an already correct value. Inject a lost response after one change, restart and reconcile without resending. Hold on drift, ambiguous readback or missing authority. Retain evidence for before, intended, observed and final state.

Attach a failing baseline and passing replay with exact build, pinned inputs, observed effects and measured effort. Start with isolated tests. This defect alone cannot close #1402.

## Stop conditions

Stop after one field. No generic setter, force overwrite, fabricated atomicity, other fields, closure or live operation. Preserve default refusal outside the approved case. Stop at four agent-hours per defect including reviews. Report the failing boundary and seek owner direction before expanding scope.

## Review gates

- [x] Grok XPR accepted the exact story design.
- [x] Separate Grok XPR accepted the exact implementation plan before implementation.
- [ ] Grok XPR accepted each PR at its current head before merge. Verify required CI and independent reviews. Renew review after changes.

Advisory consultations do not satisfy these gates. Owner authorized #1449 delivery using [formal direct sessions](plan/direct-review.md). See [delivery record](plan/delivery-checklist.md). No migration apply or cutover.

[Recovery milestones](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1402/plan/2026-12-25-recovery.md)
ACCEPTED DESIGN AND PLAN
# #1449 · One interrupted Status repair

## Boundary

The installed Live observer refuses automatic repair. Keep that behavior, all existing writers, registration and Core unchanged. Add an explicit GitHub provider operation for one public disposable plan-entry child at its published Backlog graduation, exercised only against an isolated transport. The only permitted mismatch is an approved Dev option in place of Backlog. No generic setter, other fields, transitions, receipt issuance, closure or hosted work. Direct review participants are user selections, independent of provider.

## Authority

A trusted operator pins a fresh synthetic repair authorization, separate from the expired historical credentials. Pin the entire validated Core Grant and Binding, disposable Scope, distinct reader and writer IDs, exact publication and child stream SHA-256, approved prior Status option and item revision, and Dev and Backlog mapping. Pin one unexpired single-writer window. The operator supplies independent current authorization for that entire repair, authenticated writer identity, a check that there are no competing writers, complete independent reads and a non-retrying single-field transport. Never source these pins from the command, observed mismatch or writer. Checks are cooperative. A GitHub atomic conditional update is unavailable. Unknown competing writers or loss of exclusivity require a hold.

The trusted publication reader supplies the exact committed child event bytes at the pinned Git revision and checks currency. Fold with Core reducers. Require a validated plan-entry child graduation for the exact repository, issue, transaction, source intent, policy and workflow, matching nonterminal initial Backlog state and no lifecycle transitions. Require exact binding and namespace. Derive the intended option only by mapping that published Backlog state via the authorized mapping. No requested desired value. Check the evidence and authority again at consumption, dispatch and verification.

## Independent read

Reuse #1448 BacklogReader's active grant and fixed query validation. Factor a narrow raw Status observation sharing its viewer, public Project, repository, issue, item, field, option and Owner revision checks, adding item updatedAt for versioned comparison. Require exactly two complete typed values with the expected Owner revision derived from the published projection. Accept only the pinned Dev or Backlog pair. Preserve the existing signed acknowledgement path unchanged. Raw Status evidence cannot discharge a Core pending action. No new acknowledgement or receipt authority.

## One effect

Use a stable claim key over immutable target coordinates and original publication, independent of caller, renewal and observed version. Bind the stored digest to full authorization including exact prior and version, publication evidence and the exact single SET request. Use the same durable consume-once and lookup convention as issuance. The operator owns one atomic persistent ledger with authoritative reads across processes. No replacement ledger, claim expiry reset or implicit retry.

- No claim and already correct at the exact approved Backlog prior and version means zero sends. A mismatch requires the exact authorized Dev prior and version. Any unapproved drift holds.
- With no claim, independently recheck prior, current publication, grant, expiry, writer and exclusivity before atomic consumption. Require fresh success, matching durable readback and the same checks again immediately before the sole Status SET. Never trust a response as proof. Timeout or interruption can leave an unresolved claim.
- With a consumed claim, require the exact digest and observe only. Require a complete independent Backlog read with changed version from the approved Dev prior. Hold on unchanged prior, conflicting evidence, ambiguous readback or missing authority. A consumed but unsent operation may remain pending indefinitely. No force overwrite.

## Publication and restart

After verified readback, publish deterministic repair evidence through an injected expected-tip operation. Retain the approved before, intended option, exact observed state and claim binding. Use a single evidence-only child commit on an isolated copy of the original publication. Permit idempotent recovery of that exact successor only. Require fresh verification of the published evidence, parent and unchanged native stream, authority, ledger and the same independent observed value and version again after publication. Final drift is a hold without another send. Return the verified result only then. Publication checks and effect claims are separate. The isolated proof uses the actual #1437 child 2 history and new synthetic facts. It cannot close #1402.

## Exact repair observation

The separate raw record contains Status option ID, Owner revision text and item version. Item version always means the raw item updatedAt timestamp. It is never the Owner revision. This raw read is separate from observe and verified and cannot clear pending work. The only accepted IDs are distinct, the mapped Backlog ID for published Backlog and the pinned Dev ID. Both require their exact corresponding names. In every path the Owner revision must equal the unchanged published projection revision.

- No claim and approved Backlog prior require mapped Backlog at the pinned item version. No consumption or SET.
- No claim and approved Dev prior require pinned Dev at the pinned item version. Recheck grant, expiry, writer and exclusivity. Consume exactly once, check durable binding, recheck prior and authority, then issue the one mapped Backlog SET without retry.
- Matching consumed claim for approved Dev requires mapped Backlog with item version different from the pinned Dev version, exact durable digest and current authority. Observe only, then publish the evidence and independently recheck the same record.
- All other combinations hold. This includes unchanged item version after a claimed send, a third option, changed Owner revision, missing or ambiguous readback and conflicting claim. No resend, overwrite or release of a stranded claim.
# #1449 · Implementation plan for design bdb7790147100a5cf781e23c6ce15b73390309da27612c15b0ca4ac7c02afbbd

1. Pin trunk 015952247f60df364ec27e60d2c59425c1088642. Preserve the installed Live.prepare_send hold. Require separate formal direct Grok 4.7 High acceptances of the exact design and plan and remote evidence readback before any code, tests or configuration. Recheck current ownership, base and ordinary admission. Use codex/1449-pilot. Stop at four agent-hours including reviews. No new stories, live actions, closure of fixture issues, new receipts or additional fields.
2. Start red with isolated packages/aitm-github/tests/test_status_repair.py using injected fakes and published child-shaped events. Cover already-correct zero sends, one exact SET, dropped reply and fresh instance, repeated recovery, prior or version drift, conflicting or missing claim, active competitors, writer identity, grant expiry, changed native stream, wrong issue, ambiguous read, unchanged version, interruption after consume, stale pre-send and post-publication views. Require holds and no repeat send. Run this new test in the candidate Core lane of .github/workflows/github-provider.yml alongside test_projection_reader.py because the legacy pin lacks the contract. Preserve all previous coverage.
3. In projection_reader.py share #1448 strict observation checks for the two pins without changing signed acceptance. Expose a raw repair read with fixed item query including updatedAt, exact Owner revision, complete public target and separate viewer checks. No writer observation as proof. Add status_repair.py with a frozen operator grant and explicit single operation. Validate the published child bytes against pinned hash and revision, Core fold and exact binding fields. Require decimal namespace, Backlog state, no transitions, bound policy, workflow, operation, transaction and repository. Derive Backlog from native state and pinned option. Require current independent authorization, writer and exclusive window throughout.
4. Implement stable target/publication claim key and separate digest over the whole repair grant and exact SET payload. No claim with pinned current Backlog and version is a verified no-op. For pinned Dev only, compare independently before and after successful durable consume and readback. Restrict the non-retrying transport to one Status SET. Require fresh Backlog with changed item version on recovered or successful send. A consumed claim is observe-only. Hold on unavailable evidence, prior drift, digest conflicts or ambiguity. Publish deterministic before, intended, observed and claim evidence through an operator-supplied expected-tip port. Verify exact evidence-only successor, unchanged native stream, current grant, same ledger and identical independent Status/version after publication. Support replay of only that exact publication. No GitHub atomicity claim.
5. Run provider tests, lint, formatting and external call guard. Build offline wheels and verify installed imports under network denial. Verify #1437 ledger tip 5304e95b51a161a103947ea1e9456f2754accb1c, child 2 publication 3e507f8bf7538b3b36c03f04513341c77f543fb7 and event SHA-256 5fe66c794e341129cdbfccaf87260da80879796999ba1d8307390bdf7ea39ac8. Use disconnected Git copies rooted there, file-only Git, independent simulated reader and fresh synthetic authority. Use durable SQLite unique claims committed before simulated mutation. Persist one change then lose the response and terminate the process. Restart on the same ledger, reconcile, publish real local evidence by Git compare-and-swap, verify again and replay. Assert one claim and one SET total. Prove already correct with zero sends and hold on drift, ambiguous read, competitors and missing authority. Retain exact build, inputs, prior, intended, observed and final state, publication and effect counts, failures and effort on planning. Do not modify original history.
6. Open one PR to trunk. Record clean head and tree, SAR and all applicable CI. Obtain separate direct Grok 4.7 High acceptance for the exact passing head including workflow routing. Run trusted verification on the accepted tree. Revalidate drift, merge after all gates, compare landed tree, sign retrospective, reconcile linked PR, issue and Project and retain all review rounds. Leave #1402 open.

For steps 3–5, compare the raw Status option ID, unchanged Owner revision text and item updatedAt timestamp as distinct fields. Only updatedAt is the item version. Follow the three admissible paths in the revised design and hold on every other combination.

## Mandatory claim and reader separation

P1. The frozen repair grant extends the Core grant. Store the canonical provider digest over the Core Grant with full Binding, disposable Scope, independent reader and writer IDs, exclusive window identity and expiry, original publication revision, child event SHA-256, approved prior option ID and exact name, approved raw updatedAt, pinned Dev and mapped Backlog option IDs and exact names, and the exact Status SET query and variables. The stable claim key uses only target coordinates and original publication, excluding caller, renewal, prior and version. Replacing any authorization pin must never confer another send. Test changed pins with the existing claim.

P2. Use a separate raw Status record containing option ID, exact option name, Owner revision text and updatedAt for all repair reads including the no-op, pre-SET recheck, recovery and post-publication check. The repair requires no acknowledgement receipt and cannot clear any pending Core action. Preserve receipt, authenticate, observe and verified exclusively for signed Backlog acknowledgement. Keep the signed predicate Backlog-only, with no updatedAt requirement. Test that a pinned Dev response allowed for raw comparison still fails signed verification and that a correct raw no-op uses no receipt.
FULL CANDIDATE
diff --git a/.github/workflows/github-provider.yml b/.github/workflows/github-provider.yml
index 65fb5e3e0abe781d5db776a1131467e76be13c85..dfb8b8f9cfd4fd1c88319f4c0aade6616ff210a7 100644
--- a/.github/workflows/github-provider.yml
+++ b/.github/workflows/github-provider.yml
@@ -50,7 +50,7 @@ jobs:
           uv pip check --python "$py"
           metrics=packages/aitm-github/tests/test_metrics_projection.py
           housekeeping=packages/aitm-github/tests/test_housekeeping.py
-          "$py" -m pytest -q packages/aitm-github/tests --ignore=packages/aitm-github/tests/test_local_inputs.py --ignore="$metrics" --ignore="$housekeeping" --ignore=packages/aitm-github/tests/test_project24.py --ignore=packages/aitm-github/tests/test_live_housekeeping.py --ignore=packages/aitm-github/tests/test_ordered.py --ignore=packages/aitm-github/tests/test_projection_reader.py
+          "$py" -m pytest -q packages/aitm-github/tests --ignore=packages/aitm-github/tests/test_local_inputs.py --ignore="$metrics" --ignore="$housekeeping" --ignore=packages/aitm-github/tests/test_project24.py --ignore=packages/aitm-github/tests/test_live_housekeeping.py --ignore=packages/aitm-github/tests/test_ordered.py --ignore=packages/aitm-github/tests/test_projection_reader.py --ignore=packages/aitm-github/tests/test_status_repair.py
           "$py" -I - <<'PYTHON'
           from aitm_github.project import metrics_preview
           try:
@@ -63,4 +63,4 @@ jobs:
       - name: Verify installed provider against candidate Core metrics, housekeeping and local inputs
         run: |
           export PYTHONPATH="$PWD/packages/aitm-core/src"
-          "$RUNNER_TEMP/venv/bin/python" -m pytest -q packages/aitm-github/tests/test_local_inputs.py packages/aitm-github/tests/test_metrics_projection.py packages/aitm-github/tests/test_housekeeping.py packages/aitm-github/tests/test_project24.py packages/aitm-github/tests/test_live_housekeeping.py packages/aitm-github/tests/test_ordered.py packages/aitm-github/tests/test_projection_reader.py
+          "$RUNNER_TEMP/venv/bin/python" -m pytest -q packages/aitm-github/tests/test_local_inputs.py packages/aitm-github/tests/test_metrics_projection.py packages/aitm-github/tests/test_housekeeping.py packages/aitm-github/tests/test_project24.py packages/aitm-github/tests/test_live_housekeeping.py packages/aitm-github/tests/test_ordered.py packages/aitm-github/tests/test_projection_reader.py packages/aitm-github/tests/test_status_repair.py
diff --git a/packages/aitm-github/src/aitm_github/projection_reader.py b/packages/aitm-github/src/aitm_github/projection_reader.py
index 76c2dcf658d7284c92ad1523d76ef3d398783f8a..977c2fe0ffc1bbd2a2f6d983a7e860e0127c8948 100644
--- a/packages/aitm-github/src/aitm_github/projection_reader.py
+++ b/packages/aitm-github/src/aitm_github/projection_reader.py
@@ -2,6 +2,7 @@
 
 from collections.abc import Callable, Sequence
 from dataclasses import dataclass
+from datetime import datetime
 from time import time
 
 from aitm_core.models.config import BacklogIssuer
@@ -13,7 +14,7 @@ from aitm_core.providers.projection_recovery import (
     Observation,
 )
 
-from .host import Scope
+from .host import Scope, check
 from .project import OWNER, SET, Projection
 from .source import digest, positive
 
@@ -78,6 +79,10 @@ def _expected(scope: Scope, grant: Grant) -> Acknowledgement:
 
 
 def _matches(response, scope: Scope, viewer: int, ack: Acknowledgement) -> bool:
+    return _item_matches(response, scope, viewer, ack, ack.grant.option, "Backlog")
+
+
+def _item_matches(response, scope, viewer, ack, option, name):
     grant = ack.grant
     data = response["data"]
     node = data["node"]
@@ -121,8 +126,8 @@ def _matches(response, scope: Scope, viewer: int, ack: Acknowledgement) -> bool:
         and dict(
             __typename="ProjectV2ItemFieldSingleSelectValue",
             field=dict(id=grant.field, name="Status"),
-            optionId=grant.option,
-            name="Backlog",
+            optionId=option,
+            name=name,
         )
         in rows
     )
@@ -208,3 +213,37 @@ class BacklogReader:
         except Exception:
             return None
         return None
+
+
+@dataclass(frozen=True)
+class Status:
+    """Raw item state only. Never a Core acknowledgement."""
+
+    option: str
+    name: str
+    owner: str
+    version: str
+
+
+_STATUS_QUERY = QUERY.replace("id isArchived", "id updatedAt isArchived")
+
+
+def read_status(reader: BacklogReader, dev: str) -> Status:
+    """Use the same independent viewer without granting signed acceptance."""
+    grant = reader.grant
+    check(
+        reader.active(grant)
+        and type(dev) is str
+        and dev.strip()
+        and dev != grant.option
+    )
+    expected = _expected(reader.scope, grant)
+    response = reader.read(_STATUS_QUERY, {"id": grant.item})
+    for option, name in ((grant.option, "Backlog"), (dev, "Dev")):
+        if _item_matches(response, reader.scope, reader.viewer, expected, option, name):
+            version = response["data"]["node"]["updatedAt"]
+            check(type(version) is str and version.endswith("Z") and "T" in version)
+            datetime.fromisoformat(version)
+            check(reader.active(grant))
+            return Status(option, name, expected.revision, version)
+    raise ValueError("Unverified Status")
diff --git a/packages/aitm-github/src/aitm_github/status_repair.py b/packages/aitm-github/src/aitm_github/status_repair.py
new file mode 100644
index 0000000000000000000000000000000000000000..32276447ab6beb0fc64213f9113c066acf9a3e83
--- /dev/null
+++ b/packages/aitm-github/src/aitm_github/status_repair.py
@@ -0,0 +1,217 @@
+"""Opt-in cooperative repair of one disposable child's Backlog Status."""
+
+from collections.abc import Callable
+from dataclasses import asdict, dataclass
+from hashlib import sha256
+
+from aitm_core.events import core_reducers, fold
+from aitm_core.housekeeping.operations import encode
+from aitm_core.models.events import validate_envelope
+from aitm_core.providers.housekeeping import Hold
+from aitm_core.providers.projection_recovery import Grant
+
+from .host import Scope
+from .project import SET
+from .projection_reader import BacklogReader, Status, read_status
+from .source import digest, positive
+
+
+@dataclass(frozen=True)
+class RepairGrant:
+    scope: Scope
+    grant: Grant
+    viewer: int
+    window: str
+    events_sha256: str
+    dev: str
+    prior: Status
+
+
+@dataclass(frozen=True)
+class Publication:
+    """Trusted Git reader returns the original or its sole evidence-only successor."""
+
+    tip: str
+    events: bytes
+    parent: str | None = None
+    evidence: bytes | None = None
+
+
+def _require(ok):
+    if not ok:
+        raise Hold("Unverified Status repair")
+
+
+def _native(pin: RepairGrant, raw: bytes) -> str:
+    b = pin.grant.binding
+    _require(sha256(raw).hexdigest() == pin.events_sha256)
+    lines = raw.splitlines(keepends=True)
+    first = validate_envelope(lines[0])
+    life = fold(lines, core_reducers()).domains["lifecycle"]
+    child = life.graduation
+    state = child.initial_state
+    parent, entry = child.source_id.split(":", 1)
+    _require(
+        first.type == "core.story.graduated"
+        and first.story == b.issue
+        and first.policy_digest == b.policy
+        and first.operation_id == b.transaction
+        and child.kind == "story"
+        and child.source_kind == "plan-entry"
+        and positive(child.parent)
+        and child.parent != b.issue
+        and str(child.parent) == parent
+        and entry
+        and digest(["plan-entry", child.parent, entry]) == b.source
+        and child.issue == f"github:{b.repository}#{b.issue}"
+        and child.source_intent == b.operation
+        and child.delivery_target.repository == b.repository
+        and child.delivery_target.ref == "refs/heads/trunk"
+        and state.state_id == b.state == "backlog"
+        and state.label == "Backlog"
+        and state.revision == b.workflow
+        and not state.terminal
+        and not life.transitions
+    )
+    return pin.grant.option
+
+
+@dataclass(frozen=True)
+class StatusRepair:
+    """Trusted operator ports. Never auto-register or retry the SET.
+
+    load verifies current Git origin and any evidence-only successor. publish
+    compares the original tip before append. exclusive independently checks
+    current authorization for the full pin and absence of competing writers.
+    The same durable ledger must cover all invocations and window renewals.
+    """
+
+    pin: RepairGrant
+    reader: BacklogReader
+    load: Callable[[RepairGrant], Publication]
+    publish: Callable[[RepairGrant, bytes], None]
+    writer: Callable[[], int]
+    exclusive: Callable[[RepairGrant], bool]
+    consume: Callable[[str, str], bool]
+    lookup: Callable[[str], str | None]
+    send: Callable[[dict], None]
+
+    def _check(self, source):
+        pin = self.pin
+        actor = self.writer()
+        _require(
+            self.reader.scope == pin.scope
+            and self.reader.viewer == pin.viewer
+            and self.reader.grant == pin.grant
+            and pin.window.strip()
+            and positive(actor)
+            and actor == pin.grant.actor
+            and self.load(pin) == source
+            and self.exclusive(pin) is True
+            and self.reader.active(pin.grant)
+        )
+
+    def run(self) -> Status:
+        try:
+            return self._run()
+        except Hold:
+            raise
+        except Exception:
+            # Even a transport exception can follow a successful mutation.
+            raise Hold("Status repair unavailable. Reconcile by observation.") from None
+
+    def _run(self):
+        pin = self.pin
+        g = pin.grant
+        b = g.binding
+        source = self.load(pin)
+        self._check(source)
+        intended = _native(pin, source.events)
+        original = Publication(b.publication, source.events)
+        request = dict(
+            query=SET,
+            variables=dict(
+                project=g.project,
+                item=g.item,
+                field=g.field,
+                value=dict(singleSelectOptionId=intended),
+            ),
+        )
+        key = "status:" + digest(
+            [g.repository, b.issue, g.project, g.item, g.field, b.publication]
+        )
+        binding = digest(
+            [
+                "status-repair/v1",
+                asdict(pin.scope),
+                g.model_dump(mode="json"),
+                pin.viewer,
+                pin.window,
+                pin.events_sha256,
+                asdict(pin.prior),
+                [pin.dev, "Dev"],
+                [intended, "Backlog"],
+                request,
+            ]
+        )
+        claimed = self.lookup(key)
+        prior = pin.prior
+        change = prior.option == pin.dev
+        _require(
+            (prior.option, prior.name) in ((pin.dev, "Dev"), (intended, "Backlog"))
+        )
+        observed = read_status(self.reader, pin.dev)
+        _require(observed.owner == prior.owner)
+        if change and claimed is None:
+            _require(source == original and observed == prior)
+            _require(read_status(self.reader, pin.dev) == prior)
+            self._check(original)
+            _require(self.consume(key, binding) is True)
+            _require(
+                self.lookup(key) == binding
+                and read_status(self.reader, pin.dev) == prior
+            )
+            self._check(original)
+            self.send(request)
+            observed = read_status(self.reader, pin.dev)
+        elif change:
+            _require(claimed == binding)
+        else:
+            _require(claimed is None and observed == prior)
+
+        expected = binding if change else None
+        _require(
+            observed.option == intended
+            and observed.owner == prior.owner
+            and (not change or observed.version != prior.version)
+            and self.lookup(key) == expected
+        )
+        self._check(source)
+
+        evidence = encode(
+            dict(
+                key=key,
+                binding=binding,
+                claimed=change,
+                before=asdict(prior),
+                intended=intended,
+                observed=asdict(observed),
+            )
+        )
+        if source == original:
+            self.publish(pin, evidence)
+        final = self.load(pin)
+        _require(
+            final.parent == b.publication
+            and final.tip != b.publication
+            and final.tip
+            and final.events == original.events
+            and final.evidence == evidence
+            and (source == original or final == source)
+        )
+        _require(
+            read_status(self.reader, pin.dev) == observed
+            and self.lookup(key) == expected
+        )
+        self._check(final)
+        return observed
diff --git a/packages/aitm-github/tests/test_status_repair.py b/packages/aitm-github/tests/test_status_repair.py
new file mode 100644
index 0000000000000000000000000000000000000000..f1273fe56e3f4f83bd2895c9f9231271e2d53be7
--- /dev/null
+++ b/packages/aitm-github/tests/test_status_repair.py
@@ -0,0 +1,302 @@
+"""Independent raw reads and interrupted one-field repair."""
+
+import json
+from dataclasses import replace
+from hashlib import sha256
+from unittest.mock import Mock
+
+import pytest
+import test_projection_reader
+from aitm_core.providers.housekeeping import Hold
+from aitm_core.providers.projection_recovery import verified
+from test_projection_reader import published
+
+from aitm_github.project import SET
+from aitm_github.projection_reader import Status, read_status
+from aitm_github.source import digest
+from aitm_github.status_repair import Publication, RepairGrant, StatusRepair
+
+reader_fixture = test_projection_reader.port
+
+BEFORE = "2026-12-24T12:00:00Z"
+AFTER = "2026-12-24T12:01:00Z"
+
+
+def child(b):
+    data = dict(
+        kind="story",
+        source_kind="plan-entry",
+        source_id="2:first",
+        source_digest="f" * 64,
+        issue=f"github:{b.repository}#{b.issue}",
+        parent=2,
+        source_intent=b.operation,
+        initial_state=dict(
+            workflow_id="aitm-delivery",
+            revision=b.workflow,
+            state_id="backlog",
+            label="Backlog",
+            terminal=False,
+        ),
+        delivery_target=dict(repository=b.repository, ref="refs/heads/trunk"),
+    )
+    return (
+        json.dumps(
+            dict(
+                v=1,
+                id="tx:graduation:1",
+                ts=BEFORE,
+                type="core.story.graduated",
+                story=b.issue,
+                actor=dict(kind="tool", harness="aitm-cli"),
+                operation_id=b.transaction,
+                sequence=1,
+                prior_log_digest=sha256(b"").hexdigest(),
+                data=data,
+                policy_digest=b.policy,
+            )
+        )
+        + "\n"
+    ).encode()
+
+
+@pytest.fixture
+def case(reader_fixture):
+    reader = reader_fixture
+    b = published().model_copy(update={"source": digest(["plan-entry", 2, "first"])})
+    reader = replace(reader, grant=reader.grant.model_copy(update={"binding": b}))
+    node = reader.read.return_value["data"]["node"]
+    node["updatedAt"] = BEFORE
+    owner, status = node["fieldValues"]["nodes"]
+    status.update(optionId="dev", name="Dev")
+    raw = child(b)
+    pin = RepairGrant(
+        reader.scope,
+        reader.grant,
+        reader.viewer,
+        "window",
+        sha256(raw).hexdigest(),
+        "dev",
+        Status("dev", "Dev", owner["text"], BEFORE),
+    )
+    store = Mock(return_value=Publication(b.publication, raw))
+
+    def publish(pin, body):
+        store.return_value = Publication("9" * 40, raw, b.publication, body)
+
+    ledger = {}
+
+    def consume(key, value):
+        if key in ledger:
+            return False
+        ledger[key] = value
+        return True
+
+    def send(payload):
+        assert ledger
+        assert payload == dict(
+            query=SET,
+            variables=dict(
+                project="project",
+                item="I1",
+                field="Status-id",
+                value=dict(singleSelectOptionId="backlog"),
+            ),
+        )
+        status.update(optionId="backlog", name="Backlog")
+        node["updatedAt"] = AFTER
+
+    return StatusRepair(
+        pin,
+        reader,
+        store,
+        Mock(side_effect=publish),
+        Mock(return_value=7),
+        Mock(return_value=True),
+        Mock(side_effect=consume),
+        ledger.get,
+        Mock(side_effect=send),
+    )
+
+
+def node(c):
+    return c.reader.read.return_value["data"]["node"]
+
+
+def test_default_signed_reader_rejects_dev(reader_fixture):
+    n = reader_fixture.read.return_value["data"]["node"]
+    n.update(updatedAt=BEFORE)
+    n["fieldValues"]["nodes"][1].update(optionId="dev", name="Dev")
+    assert read_status(reader_fixture, "dev").name == "Dev"
+    assert not verified(reader_fixture, published(), lambda: True)
+
+
+def test_noop(case):
+    node(case)["fieldValues"]["nodes"][1].update(optionId="backlog", name="Backlog")
+    prior = replace(case.pin.prior, option="backlog", name="Backlog")
+    assert replace(case, pin=replace(case.pin, prior=prior)).run() == prior
+    case.consume.assert_not_called()
+    case.send.assert_not_called()
+    case.reader.records.assert_not_called()
+
+
+def test_success(case):
+    assert case.run().version == AFTER
+    assert replace(case).run().version == AFTER
+    case.publish.assert_called_once()
+    case.consume.assert_called_once()
+    case.send.assert_called_once()
+
+
+def test_loss(case):
+    send = case.send.side_effect
+
+    def lost(payload):
+        send(payload)
+        raise TimeoutError
+
+    case.send.side_effect = lost
+    with pytest.raises(Hold):
+        case.run()
+    case.publish.assert_not_called()
+    assert replace(case).run().option == "backlog"
+    for pin in (
+        replace(case.pin, window="renewed"),
+        replace(case.pin, prior=replace(case.pin.prior, version=AFTER)),
+    ):
+        with pytest.raises(Hold):
+            replace(case, pin=pin).run()
+    case.send.assert_called_once()
+    case.consume.assert_called_once()
+
+
+@pytest.mark.parametrize(
+    "mode",
+    [
+        "prior",
+        "owner",
+        "version",
+        "wrong",
+        "ambiguous",
+        "writer",
+        "competitor",
+        "expiry",
+        "native",
+        "foreign",
+        "claim",
+        "missing",
+        "revoked",
+        "published",
+        "clock",
+    ],
+)
+def test_refusal(case, mode):
+    n = node(case)
+    if mode == "prior":
+        n["fieldValues"]["nodes"][1]["optionId"] = "other"
+    if mode == "owner":
+        n["fieldValues"]["nodes"][0]["text"] = "other"
+    if mode == "version":
+        n["updatedAt"] = AFTER
+    if mode == "wrong":
+        n["content"]["number"] = 2
+    if mode == "ambiguous":
+        n["fieldValues"]["nodes"] *= 2
+    if mode == "writer":
+        case.writer.return_value = 9
+    if mode == "competitor":
+        case.exclusive.return_value = False
+    if mode == "expiry":
+        g = case.pin.grant.model_copy(update={"expires": 1})
+        case = replace(
+            case, pin=replace(case.pin, grant=g), reader=replace(case.reader, grant=g)
+        )
+    if mode == "native":
+        case.load.return_value = replace(case.load.return_value, events=b"")
+    if mode == "foreign":
+        case.load.return_value = replace(case.load.return_value, tip="1" * 40)
+    if mode == "claim":
+        case = replace(case, lookup=lambda _: "conflict")
+    if mode == "missing":
+        case = replace(case, lookup=lambda _: None)
+    if mode == "revoked":
+        case.reader.authorized.return_value = False
+    if mode == "published":
+        case.load.return_value = replace(case.load.return_value, evidence=b"bad")
+    if mode == "clock":
+        n["updatedAt"] = "missing"
+    with pytest.raises(Hold):
+        case.run()
+    case.send.assert_not_called()
+
+
+@pytest.mark.parametrize("mode", ["version", "interrupted", "competing"])
+def test_after_consume(case, mode):
+    consume = case.consume.side_effect
+
+    def drift(*args):
+        assert consume(*args)
+        if mode == "version":
+            node(case)["updatedAt"] = AFTER
+        if mode == "interrupted":
+            raise TimeoutError
+        if mode == "competing":
+            case.exclusive.return_value = False
+        return True
+
+    case.consume.side_effect = drift
+    with pytest.raises(Hold):
+        case.run()
+    node(case)["updatedAt"] = BEFORE
+    case.exclusive.return_value = True
+    with pytest.raises(Hold):
+        replace(case).run()
+    case.consume.assert_called_once()
+    case.send.assert_not_called()
+
+
+@pytest.mark.parametrize(
+    "mode", ["unchanged", "post-publication", "publication", "post-owner"]
+)
+def test_late_drift(case, mode):
+    action = case.send if mode == "unchanged" else case.publish
+    original = action.side_effect
+
+    def drift(*args):
+        original(*args)
+        if mode == "publication":
+            case.load.return_value = replace(case.load.return_value, evidence=b"wrong")
+        elif mode == "post-owner":
+            node(case)["fieldValues"]["nodes"][0]["text"] = "changed"
+        else:
+            node(case)["updatedAt"] = BEFORE
+
+    action.side_effect = drift
+    with pytest.raises(Hold):
+        case.run()
+    with pytest.raises(Hold):
+        replace(case).run()
+    case.send.assert_called_once()
+
+
+@pytest.mark.parametrize("change", ["state", "operation", "policy", "issue", "source"])
+def test_foreign_native_even_with_matching_hash(case, change):
+    event = json.loads(case.load.return_value.events)
+    if change == "state":
+        event["data"]["initial_state"].update(state_id="dev", label="Dev")
+    if change == "operation":
+        event["data"]["source_intent"] = "other"
+    if change == "policy":
+        event["policy_digest"] = "0" * 64
+    if change == "issue":
+        event["story"] = 3
+    if change == "source":
+        event["data"]["source_id"] = "2:other"
+    raw = (json.dumps(event) + "\n").encode()
+    case.load.return_value = replace(case.load.return_value, events=raw)
+    with pytest.raises(Hold):
+        replace(
+            case, pin=replace(case.pin, events_sha256=sha256(raw).hexdigest())
+        ).run()
+    case.consume.assert_not_called()
+    case.send.assert_not_called()
Prechange separate reader for context
"""Read-only evidence for one published public disposable Backlog projection."""

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from time import time

from aitm_core.models.config import BacklogIssuer
from aitm_core.providers.backlog import ActionKey, IssueRef, PublishedStory
from aitm_core.providers.projection_recovery import (
    Acknowledgement,
    Binding,
    Grant,
    Observation,
)

from .host import Scope
from .project import OWNER, SET, Projection
from .source import digest, positive

QUERY = """query BacklogItem($id:ID!){
 viewer{databaseId}
 node(id:$id){... on ProjectV2Item{
  id isArchived project{id number title public closed}
  content{__typename ... on Issue{id number repository{databaseId nameWithOwner visibility}}}
  fieldValues(first:100){totalCount pageInfo{hasNextPage} nodes{
   __typename
   ... on ProjectV2ItemFieldSingleSelectValue{
    optionId name field{... on ProjectV2FieldCommon{id name}}}
   ... on ProjectV2ItemFieldTextValue{
    text field{... on ProjectV2FieldCommon{id name}}}
  }}
 }}
}"""

# The operator's original request bytes are comparison data only.
_ADMIT = """mutation Admit($project:ID!,$content:ID!){
 addProjectV2ItemById(input:{projectId:$project,contentId:$content}){item{id}}}"""


def _expected(scope: Scope, grant: Grant) -> Acknowledgement:
    b = grant.binding
    issuer = BacklogIssuer(
        backlog="github",
        backlog_repository=b.repository,
        numbering_namespace=b.namespace,
    )
    publication = PublishedStory(
        issue=IssueRef(issuer=issuer, number=b.issue), planning_commit=b.publication
    )
    action = ActionKey(operation_id=b.operation, action_id=b.action)
    projection = Projection(publication, action, grant.item, (), status="Backlog")
    steps = projection.stages(
        {"Status": {"options": [{"name": "Backlog", "id": grant.option}]}}
    )
    fields = dict(scope.fields)
    requests = [
        dict(
            query=_ADMIT,
            variables=dict(project=grant.project, content=grant.issue_node),
        )
    ]
    for name, value, _ in steps[1:]:
        kind = "text" if name == OWNER else "singleSelectOptionId"
        requests.append(
            dict(
                query=SET,
                variables=dict(
                    project=grant.project,
                    item=grant.item,
                    field=fields[name],
                    value={kind: value},
                ),
            )
        )
    return Acknowledgement(
        grant=grant, revision=steps[-1][2][OWNER], request_digest=digest(requests)
    )


def _matches(response, scope: Scope, viewer: int, ack: Acknowledgement) -> bool:
    grant = ack.grant
    data = response["data"]
    node = data["node"]
    project = node["project"]
    issue = node["content"]
    repo = issue["repository"]
    values = node["fieldValues"]
    rows = values["nodes"]
    owner = dict(scope.fields)[OWNER]
    return (
        "errors" not in response
        and positive(data["viewer"]["databaseId"])
        and data["viewer"]["databaseId"] == viewer
        and node["id"] == grant.item
        and node["isArchived"] is False
        and project["id"] == grant.project
        and project["public"] is True
        and project["closed"] is False
        and project["title"] == scope.project_title
        and positive(project["number"])
        and project["number"] == scope.project_number
        and issue["__typename"] == "Issue"
        and issue["id"] == grant.issue_node
        and positive(issue["number"])
        and issue["number"] == grant.binding.issue
        and repo["nameWithOwner"] == scope.repository
        and repo["visibility"] == "PUBLIC"
        and positive(repo["databaseId"])
        and repo["databaseId"] == grant.repository
        and values["pageInfo"]["hasNextPage"] is False
        and positive(values["totalCount"])
        and values["totalCount"] == 2
        and type(rows) is list
        and len(rows) == 2
        and dict(
            __typename="ProjectV2ItemFieldTextValue",
            field=dict(id=owner, name=OWNER),
            text=ack.revision,
        )
        in rows
        and dict(
            __typename="ProjectV2ItemFieldSingleSelectValue",
            field=dict(id=grant.field, name="Status"),
            optionId=grant.option,
            name="Backlog",
        )
        in rows
    )


@dataclass(frozen=True)
class BacklogReader:
    """Operator-injected ProjectionReader. The operator independently pins
    the writer grant, distinct authenticated reader, and issuer verifier.
    Records must return all current durable (body, signature) pairs for the
    grant. Only the issuer's key is trusted. Never wire writer callbacks here.
    """

    scope: Scope
    grant: Grant
    viewer: int
    authorized: Callable[[Grant], bool]
    records: Callable[[Grant], Sequence[tuple[bytes, bytes]]]
    verify: Callable[[bytes, bytes], bool]
    read: Callable[[str, dict], dict]

    def resolve(self, binding: Binding) -> Grant | None:
        if self.active(self.grant) and self.grant.binding == binding:
            return self.grant
        return None

    def active(self, grant: Grant) -> bool:
        try:
            b = grant.binding
            return (
                type(grant) is Grant
                and Grant.model_validate(grant) == self.grant == grant
                and b.state == "backlog"
                and b.repository == self.scope.repository
                and str(grant.repository)
                == b.namespace
                == str(self.scope.repository_id)
                and grant.actor == self.scope.actor_id
                and positive(self.viewer)
                and grant.actor != self.viewer
                and grant.project == self.scope.project
                and grant.field == dict(self.scope.fields)["Status"]
                and self.authorized(grant) is True
                and grant.expires > time()
            )
        except Exception:
            # A failed authority dependency must leave installed recovery pending.
            return False

    def receipt(self, grant: Grant) -> Acknowledgement | None:
        try:
            if not self.active(grant):
                return None
            expected = _expected(self.scope, grant)
            ((body, signature),) = self.records(grant)
            if (
                type(body) is bytes
                and type(signature) is bytes
                and signature
                and body == expected.model_dump_json().encode()
                and self.verify(body, signature) is True
            ):
                return expected
        except Exception:
            return None
        return None

    def authenticate(self, receipt: Acknowledgement) -> bool:
        return type(receipt) is Acknowledgement and self.receipt(self.grant) == receipt

    def observe(self, grant: Grant) -> Observation | None:
        try:
            ack = self.receipt(grant)
            if ack is None:
                return None
            response = self.read(QUERY, {"id": grant.item})
            if (
                _matches(response, self.scope, self.viewer, ack)
                and self.authenticate(ack)
                and self.active(grant)
            ):
                return Observation(grant=grant, revision=ack.revision, complete=True)
        except Exception:
            return None
        return None
OBSERVATIONS AND AUTHENTICATED CHECKS
Original #1437 child 2 3e507f8bf7538b3b36c03f04513341c77f543fb7 5fe66c794e341129cdbfccaf87260da80879796999ba1d8307390bdf7ea39ac8 workflow_id='aitm-delivery' revision='f9c4d2734b7caefc5f038be95bb7fec045bb1552715d50707b98bdcde1b61ca7' state_id='backlog' label='Backlog' terminal=False capability=None
Installed Live.prepare_send, synthetic pages only, observed Observation(value='dev', version='80665e2dff0af832c583beeb258b656387102c716a342a1635c83b0a2c4ec9e1', complete=True) desired backlog, Hold: repair status on #2 manually with authorization and re-read before resuming
8aed8880e9879ef819130774b565ef25183c6476109629dfb9d2766bc86ced14  aitm_core-0.1.0-py3-none-any.whl
fd21042dadbac772aebf0b1b8c8ae4c974ca0b83035bc2aded27f81ba76d8493  aitm_github-0.2.0-py3-none-any.whl
Python 3.13.9 -IB network denied. Original records tip 5304e95b51a161a103947ea1e9456f2754accb1c matches #1437 ledger. Exact child publication is its ancestor. Original grants expired, no reuse for authority.
# #1449 · Installed replay

25 December 2026 UTC from 08:02 to 08:21, about 19 minutes elapsed including document review waits. [Baseline](baseline.txt) on 015952247f60df364ec27e60d2c59425c1088642 folded #1437 child 2 and reproduced the live helper's manual repair hold on simulated pages. New isolated test collection first failed on the missing raw Status type. Candidate 3112184371a3b945c7c8c454237b5d9c4359fb5e passed 31 new cases, 685 installed provider tests, formatting, lint and external call guard. Core wheel identical to baseline, provider source compared byte for byte with installed modules.

[Wheel hashes](evidence/wheels.txt) · [Dependencies](evidence/packages.txt) · [Replay driver](evidence/proof.py) · [Phases](evidence/run.sh) · [Results and claim evidence](evidence/results.json) · [Checksums](evidence/SHA256SUMS)

## Reproduction boundary

Use Python 3.13.9, uv build --offline --package aitm-core --wheel and uv build --offline --wheel --no-sources packages/aitm-github. Install local wheels and pytest in a fresh environment. Use a fresh private scratch directory D, exact candidate W and the private #1437 fixture F. R is F/qualified/pre/root and H is 3e507f8bf7538b3b36c03f04513341c77f543fb7. Verify records.bundle with Git against the [original ledger](../../1437/plan/ledger.json) tip 5304e95b51a161a103947ea1e9456f2754accb1c. Use absolute paths. Source the phases script with iso running the installed interpreter -IB through macOS sandbox-exec deny network*, fresh HOME and TMPDIR, isolated PATH, GIT_CONFIG_GLOBAL=/dev/null, GIT_CONFIG_NOSYSTEM=1, GIT_ALLOW_PROTOCOL=file and GIT_TERMINAL_PROMPT=0. No hosted operation. Original bundle and fixture data remain private and unchanged.

Each replay store starts with a new proof ref at the actual child publication on its own disconnected copy. The trusted test operator reads the original binding and board steps 0–3, verifies the event digest and uses fresh synthetic authority. Writer 7, independent viewer 8, item I2. Prior Dev is deliberate. The separate no-op copy starts at Backlog. Item timestamps are synthetic. The strict independent reader checks the unchanged published Owner revision. No acknowledgement receipt path is used. SQLite synchronous FULL commits a unique claim before the one simulated request. Local Git update-ref compares the exact prior tip for an evidence-only child commit. Every load checks the parent, changed path and child bytes.

## Observed outcomes

- Correct Backlog yielded zero consumes and zero sends. Version drift, duplicate fields, missing authority and a competing writer held with no effect.
- One Dev to Backlog SET persisted. The process exited 75 before returning the reply. A fresh process read the matching claim and independently observed Backlog with changed updatedAt and unchanged Owner. It published 8f0641902f1169ce626ac3572457afb3ca2cfcdd and observed the same record again. Replay left that tip unchanged. Total one claim, one SET and zero resends.
- This proof requires cooperative single-writer exclusion, authoritative current reads, durable claim storage and a non-retrying transport. It proves neither remote atomicity nor hosted qualification. It does not release Core pending work or advance the child.
{
  "phases": [
    {
      "phase": "correct",
      "result": "verified",
      "before": "3e507f8bf7538b3b36c03f04513341c77f543fb7",
      "after": "2a146dfec22ebc64012c5b5d51a8be1264f3abb6",
      "reads": [
        [
          "3e507f8bf7538b3b36c03f04513341c77f543fb7",
          "backlog",
          "2026-12-25T08:00:00Z"
        ],
        [
          "2a146dfec22ebc64012c5b5d51a8be1264f3abb6",
          "backlog",
          "2026-12-25T08:00:00Z"
        ]
      ],
      "claims": 0,
      "sends": 0,
      "final": [
        "backlog",
        "Backlog",
        "2026-12-25T08:00:00Z"
      ]
    },
    {
      "phase": "drift",
      "result": "hold",
      "before": "3e507f8bf7538b3b36c03f04513341c77f543fb7",
      "after": "3e507f8bf7538b3b36c03f04513341c77f543fb7",
      "reads": [
        [
          "3e507f8bf7538b3b36c03f04513341c77f543fb7",
          "dev",
          "2026-12-25T08:00:00Z"
        ]
      ],
      "claims": 0,
      "sends": 0,
      "final": [
        "dev",
        "Dev",
        "2026-12-25T08:00:00Z"
      ]
    },
    {
      "phase": "ambiguous",
      "result": "hold",
      "before": "3e507f8bf7538b3b36c03f04513341c77f543fb7",
      "after": "3e507f8bf7538b3b36c03f04513341c77f543fb7",
      "reads": [
        [
          "3e507f8bf7538b3b36c03f04513341c77f543fb7",
          "dev",
          "2026-12-25T08:00:00Z"
        ]
      ],
      "claims": 0,
      "sends": 0,
      "final": [
        "dev",
        "Dev",
        "2026-12-25T08:00:00Z"
      ]
    },
    {
      "phase": "missing",
      "result": "hold",
      "before": "3e507f8bf7538b3b36c03f04513341c77f543fb7",
      "after": "3e507f8bf7538b3b36c03f04513341c77f543fb7",
      "reads": [],
      "claims": 0,
      "sends": 0,
      "final": [
        "dev",
        "Dev",
        "2026-12-25T08:00:00Z"
      ]
    },
    {
      "phase": "competitor",
      "result": "hold",
      "before": "3e507f8bf7538b3b36c03f04513341c77f543fb7",
      "after": "3e507f8bf7538b3b36c03f04513341c77f543fb7",
      "reads": [],
      "claims": 0,
      "sends": 0,
      "final": [
        "dev",
        "Dev",
        "2026-12-25T08:00:00Z"
      ]
    },
    {
      "phase": "recover",
      "result": "verified",
      "before": "3e507f8bf7538b3b36c03f04513341c77f543fb7",
      "after": "8f0641902f1169ce626ac3572457afb3ca2cfcdd",
      "reads": [
        [
          "3e507f8bf7538b3b36c03f04513341c77f543fb7",
          "backlog",
          "2026-12-25T08:00:01Z"
        ],
        [
          "8f0641902f1169ce626ac3572457afb3ca2cfcdd",
          "backlog",
          "2026-12-25T08:00:01Z"
        ]
      ],
      "claims": 1,
      "sends": 1,
      "final": [
        "backlog",
        "Backlog",
        "2026-12-25T08:00:01Z"
      ]
    },
    {
      "phase": "replay",
      "result": "verified",
      "before": "8f0641902f1169ce626ac3572457afb3ca2cfcdd",
      "after": "8f0641902f1169ce626ac3572457afb3ca2cfcdd",
      "reads": [
        [
          "8f0641902f1169ce626ac3572457afb3ca2cfcdd",
          "backlog",
          "2026-12-25T08:00:01Z"
        ],
        [
          "8f0641902f1169ce626ac3572457afb3ca2cfcdd",
          "backlog",
          "2026-12-25T08:00:01Z"
        ]
      ],
      "claims": 1,
      "sends": 1,
      "final": [
        "backlog",
        "Backlog",
        "2026-12-25T08:00:01Z"
      ]
    }
  ],
  "crash": {
    "exit": 75,
    "observed": "committed single Status SET, dropping response"
  },
  "correct": {
    "before": {
      "name": "Backlog",
      "option": "backlog",
      "owner": "4d9cc9d99e60ddf7bda4de1634cf478ddfafbcc08165e4ef0798cf42b43c40ea",
      "version": "2026-12-25T08:00:00Z"
    },
    "binding": "fe4e930853169b59991c724ffc54e7694f177f141d5ceeec0d363d722e6fa4af",
    "claimed": false,
    "intended": "backlog",
    "key": "status:a866c38814a0f767ee132a3b9cbebd5465d4ba8760b0e37d464c50f8a6bee1cc",
    "observed": {
      "name": "Backlog",
      "option": "backlog",
      "owner": "4d9cc9d99e60ddf7bda4de1634cf478ddfafbcc08165e4ef0798cf42b43c40ea",
      "version": "2026-12-25T08:00:00Z"
    }
  },
  "repair": {
    "before": {
      "name": "Dev",
      "option": "dev",
      "owner": "4d9cc9d99e60ddf7bda4de1634cf478ddfafbcc08165e4ef0798cf42b43c40ea",
      "version": "2026-12-25T08:00:00Z"
    },
    "binding": "d0d51fff02c26a7a5b519775ef7795f7bd0392aace75e8fe65b902703c5614cb",
    "claimed": true,
    "intended": "backlog",
    "key": "status:a866c38814a0f767ee132a3b9cbebd5465d4ba8760b0e37d464c50f8a6bee1cc",
    "observed": {
      "name": "Backlog",
      "option": "backlog",
      "owner": "4d9cc9d99e60ddf7bda4de1634cf478ddfafbcc08165e4ef0798cf42b43c40ea",
      "version": "2026-12-25T08:00:01Z"
    }
  },
  "pins": {
    "binding": "1cb62ba62118787240cf75626119fae7e41e52e39f0475e1971fea38b4992a32",
    "records_bundle": "2399ad9083c049b83a04d33a1d86d25ec3bc873b1526eefcd6587297a19bc3ac"
  }
}
{"parents":["015952247f60df364ec27e60d2c59425c1088642","3112184371a3b945c7c8c454237b5d9c4359fb5e"],"sha":"1134952ad131ba09afe7aef29fe071415defa0dc","tree":"d6e795705aeca07f2cc73bc2338376b32dabf055"}
[{"link":"https://github.com/kburson/aitm/actions/runs/51754410865/job/160000379842","name":"Core Python","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51754410667/job/159996453559","name":"aitm-ci","state":"SUCCESS","workflow":"CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51754410667/job/159996347930","name":"collect-evidence","state":"SUCCESS","workflow":"CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51754410608/job/159995737752","name":"Integration cap and #1045 coverage floor","state":"SUCCESS","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51754410608/job/159995740462","name":"Build and archive the HTML coverage report","state":"SKIPPED","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51754410608/job/159995740494","name":"Refresh GitHub Pages","state":"SKIPPED","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51754410865/job/159995434264","name":"Core wheel / Core wheel qualification","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51754410865/job/159994685457","name":"Core tests (git-1)","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51754410865/job/159994685511","name":"Core Linux containment","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51754410865/job/159994685453","name":"Core tests (git-4)","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51754410865/job/159994685476","name":"Core tests (git-3)","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51754410865/job/159994685418","name":"Core tests (git-2)","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51754410865/job/159994685464","name":"Core tests (unit)","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51754410558/job/159994695157","name":"Publish verified Core release","state":"SKIPPED","workflow":"Core release"},{"link":"https://github.com/kburson/aitm/actions/runs/51754410865/job/159994620923","name":"Core wheel / Core installed wheel (linux)","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51754410608/job/159994549935","name":"Collect full test inventory (linux)","state":"SUCCESS","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51754410597/job/159994549979","name":"history","state":"SUCCESS","workflow":"Private history"},{"link":"https://github.com/kburson/aitm/actions/runs/51754410558/job/159994550424","name":"Core release candidate","state":"SUCCESS","workflow":"Core release"},{"link":"https://github.com/kburson/aitm/actions/runs/51754410653/job/159994550511","name":"agent-cost","state":"SUCCESS","workflow":"Private Agent Cost"},{"link":"https://github.com/kburson/aitm/actions/runs/51754410667/job/159994550813","name":"quality","state":"SUCCESS","workflow":"CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51754410811/job/159994550450","name":"github-provider","state":"SUCCESS","workflow":"Private GitHub provider"},{"link":"https://github.com/kburson/aitm/actions/runs/51754410667/job/159994551181","name":"file-checks","state":"SUCCESS","workflow":"CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51754410667/job/159994551197","name":"python-base","state":"SUCCESS","workflow":"CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51754410608/job/159994550506","name":"Measure usage coverage","state":"SUCCESS","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51754410608/job/159994550350","name":"Measure tooling coverage","state":"SUCCESS","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51754410631/job/159994550078","name":"viewer","state":"SUCCESS","workflow":"Private viewer"},{"link":"https://github.com/kburson/aitm/actions/runs/51754410608/job/159994550217","name":"Measure core coverage","state":"SUCCESS","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51754410670/job/159994550347","name":"Core release checker fixtures","state":"SUCCESS","workflow":"Verify published Core"},{"link":"https://github.com/kburson/aitm/actions/runs/51754410530/job/159994549991","name":"tia","state":"SUCCESS","workflow":"Private TIA"},{"link":"https://github.com/kburson/aitm/actions/runs/51754410667/job/159994551190","name":"python","state":"SUCCESS","workflow":"CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51754410865/job/159994551700","name":"Core wheel / Core wheel artifact","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51754410865/job/159994551214","name":"Core test plan","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51754410670/job/159994551995","name":"Core released wheel (${{ matrix.host }})","state":"SKIPPED","workflow":"Verify published Core"},{"link":"https://github.com/kburson/aitm/actions/runs/51754410670/job/159994552231","name":"Core hosted published-wheel qualification","state":"SKIPPED","workflow":"Verify published Core"}]
END-1449-1454
