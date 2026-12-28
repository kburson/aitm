Formal off-platform independent XPR Grok 4.7 High for Codex-authored kburson/aitm #1476 PR #1477 round 1. UTC 2026-12-28T07:06:55Z. Review for compliance, correctness, regressions and test quality on trunk base 85d27e75b21e2d9699ecb0638f89b1a813a40bdc head eefc8a5f3184b888149f6357fcec4cede432e48c tree f3af000e920be0f2dbacbd9f5c8b2c68da22e7f3. No tools, network, delegation or changes. Owner-approved story, design and test scope follows.
Part of #1455. In #1475, three field updates took nearly 15 minutes and ten planning commits. Spike E recovered from an interruption with one audit commit in an offline prototype.

As the owner, I want one clear record of what changed when I sign off a story or epic.

- [ ] Read the project values, apply only needed changes and verify the results. Publish one audit commit per signoff with the subject, actor, time, operation, original and final values, and outcomes. No per-field signatures or proposal, claim and confirmation commits.
- [ ] Keep the original values locally until publication. Interrupt after two writes, restart and verify only missing changes run. Retrying a completed signoff adds no writes or commits. A rejected write prevents successful signoff.
- [ ] Rerun #1475 on the installed build using disconnected copies. Close the child, promote and close the parent. Verify both terminal states, all 14 existing checks per subject, receipts, no pending effects and one audit commit each. Missing or stale child evidence must prevent parent closure. Report elapsed times.

Scope is signoff only. No live operations.
Single writer, recovery in same workspace. Use existing invocation schedule. No per-field permits. No activation or migration changes. Apply only to configured GitHub signoff. Compare readbacks with target values and include the manifest in the ordinary close transaction. Existing policies and 14 checks remain. Stop on refusal.
# #1475 passed on #1476 in a disconnected installation

Local commit 45988237207312103cb34ba4346477a2fdf33c8d. Both installed wheels matched all 328 Python source files. No hosted delivery or activation. [Readbacks, timings and audit records](evidence/1475-on-1476.json).

| Fixture | Result | Signoff elapsed | Audit commit |
|---|---|---:|---|
| Child 900002 | Done, CLOSED, 14 checks, 0 pending | 80 s including interruption and restart | 41fdc230 |
| Parent 900001 | Done, CLOSED, 14 checks, 0 pending | 59 s | afed32a2 |

One commit each contains the audit and terminal receipt. The installed connection used one signed schedule per invocation and no per-field permits. It checked the project during signoff instead of queuing a separate projection audit. Each subject had six writes covering Actual, Actual Coverage, Disposition, Cost, issue closure and status. Retry returned the retained receipts with no new writes or commits.

- After SIGKILL at write two, both issues were open and Git unchanged. The same workspace retained original values locally. Restart applied only the remaining four changes and removed the recovery file after verified publication.
- Ordinary parent promotion was a separate transition. Two copies of the input evidence omitted the child proof or used an older child close operation. Installed signoff refused both before any parent writes. Valid evidence closed the parent.
- File Git and simulated GitHub were network isolated. The installed reader checked the merge and its two parents. The test verifier read the published child receipt and compared project values with the fixture database. A fresh process checked the final remote, ordered checks, database, commit counts and pending state.
- Fixture preparation reused the exact #1457 candidate and historical review response with a new local binding. The first promotion reported missing or mismatched evidence. An unchanged traced retry succeeded. Cause unresolved. Installed feature and simulated CI checks both passed 19/19.

Test runs passed 5,368 Core unit tests and 778 GitHub tests. The GitHub tests used the installed wheels after a source-only invocation lacked extension metadata. The 45-minute window started at 06:05:38 UTC on 28 December 2026. Completed both retries and independent verification by 06:24:44 UTC.
Latest delta since the offline run includes CI routing, tests and aggregate request verifier fix. Installed build matched 328 modules and independently verified the saved results including native aggregate verification. Earlier pinned Core provider lane lacks housekeeping, so signoff tests now run in the candidate Core lane. Prior low branch coverage prompted a parent test that found incomplete audit reconstruction. Both are addressed.
900002 done delivered 14 ordered checks passed, CLOSED, Done, 6 provider writes verified, 0 pending, 1 commit 41fdc2302344d5bab06570a802b8bfac2ebb99c3
operation closeout-fb755fb888ede4050312101108325fa90ffac940b8fa2963819ba610fa6d8ea4 audit 9c611b7789bd2019c41ecea1f047d96cfee17131e905ac120a819ddf0f88b6c8
900001 done delivered 14 ordered checks passed, CLOSED, Done, 6 provider writes verified, 0 pending, 1 commit afed32a22bf48bc588c7656f8cf11eb3f64cb11b
operation closeout-d2e9e0b714a5c9eda544ea1777dd67a73df84ff7c180ece8c82717f010b0ef6c audit 73be2ce6174a7e387bbbbd60dcde32284880c2399275fa2f34658d87cb4dccec
verified file remote afed32a22bf48bc588c7656f8cf11eb3f64cb11b
verified afed32a22bf48bc588c7656f8cf11eb3f64cb11b
[{"bucket":"pass","link":"https://github.com/kburson/aitm/actions/runs/52242967941/job/161562469157","name":"Core Python","state":"SUCCESS","workflow":"Core CI"},{"bucket":"pass","link":"https://github.com/kburson/aitm/actions/runs/52242967932/job/161558253187","name":"aitm-ci","state":"SUCCESS","workflow":"CI"},{"bucket":"pass","link":"https://github.com/kburson/aitm/actions/runs/52242967932/job/161558162180","name":"collect-evidence","state":"SUCCESS","workflow":"CI"},{"bucket":"pass","link":"https://github.com/kburson/aitm/actions/runs/52242967999/job/161557648350","name":"Integration cap and #1045 coverage floor","state":"SUCCESS","workflow":"Publish code coverage"},{"bucket":"skipping","link":"https://github.com/kburson/aitm/actions/runs/52242967999/job/161557650567","name":"Build and archive the HTML coverage report","state":"SKIPPED","workflow":"Publish code coverage"},{"bucket":"skipping","link":"https://github.com/kburson/aitm/actions/runs/52242967999/job/161557651085","name":"Refresh GitHub Pages","state":"SKIPPED","workflow":"Publish code coverage"},{"bucket":"pass","link":"https://github.com/kburson/aitm/actions/runs/52242967941/job/161557548145","name":"Core wheel / Core wheel qualification","state":"SUCCESS","workflow":"Core CI"},{"bucket":"pass","link":"https://github.com/kburson/aitm/actions/runs/52242967941/job/161556788894","name":"Core tests (git-1)","state":"SUCCESS","workflow":"Core CI"},{"bucket":"pass","link":"https://github.com/kburson/aitm/actions/runs/52242967941/job/161556789143","name":"Core Linux containment","state":"SUCCESS","workflow":"Core CI"},{"bucket":"pass","link":"https://github.com/kburson/aitm/actions/runs/52242967941/job/161556788931","name":"Core tests (git-2)","state":"SUCCESS","workflow":"Core CI"},{"bucket":"pass","link":"https://github.com/kburson/aitm/actions/runs/52242967941/job/161556788884","name":"Core tests (git-4)","state":"SUCCESS","workflow":"Core CI"},{"bucket":"pass","link":"https://github.com/kburson/aitm/actions/runs/52242967941/job/161556788912","name":"Core tests (unit)","state":"SUCCESS","workflow":"Core CI"},{"bucket":"pass","link":"https://github.com/kburson/aitm/actions/runs/52242967941/job/161556788921","name":"Core tests (git-3)","state":"SUCCESS","workflow":"Core CI"},{"bucket":"pass","link":"https://github.com/kburson/aitm/actions/runs/52242967941/job/161556683501","name":"Core wheel / Core installed wheel (linux)","state":"SUCCESS","workflow":"Core CI"},{"bucket":"pass","link":"https://github.com/kburson/aitm/actions/runs/52242967941/job/161556609760","name":"Core wheel / Core wheel artifact","state":"SUCCESS","workflow":"Core CI"},{"bucket":"pass","link":"https://github.com/kburson/aitm/actions/runs/52242967941/job/161556609387","name":"Core test plan","state":"SUCCESS","workflow":"Core CI"},{"bucket":"skipping","link":"https://github.com/kburson/aitm/actions/runs/52242968094/job/161556573199","name":"Publish verified Core release","state":"SKIPPED","workflow":"Core release"},{"bucket":"pass","link":"https://github.com/kburson/aitm/actions/runs/52242967932/job/161556496096","name":"python","state":"SUCCESS","workflow":"CI"},{"bucket":"pass","link":"https://github.com/kburson/aitm/actions/runs/52242967932/job/161556496095","name":"python-base","state":"SUCCESS","workflow":"CI"},{"bucket":"pass","link":"https://github.com/kburson/aitm/actions/runs/52242967932/job/161556496197","name":"quality","state":"SUCCESS","workflow":"CI"},{"bucket":"pass","link":"https://github.com/kburson/aitm/actions/runs/52242967932/job/161556495789","name":"file-checks","state":"SUCCESS","workflow":"CI"},{"bucket":"pass","link":"https://github.com/kburson/aitm/actions/runs/52242967970/job/161556453749","name":"viewer","state":"SUCCESS","workflow":"Private viewer"},{"bucket":"pass","link":"https://github.com/kburson/aitm/actions/runs/52242967999/job/161556453912","name":"Measure core coverage","state":"SUCCESS","workflow":"Publish code coverage"},{"bucket":"pass","link":"https://github.com/kburson/aitm/actions/runs/52242967999/job/161556454027","name":"Collect full test inventory (linux)","state":"SUCCESS","workflow":"Publish code coverage"},{"bucket":"pass","link":"https://github.com/kburson/aitm/actions/runs/52242967999/job/161556453542","name":"Measure usage coverage","state":"SUCCESS","workflow":"Publish code coverage"},{"bucket":"pass","link":"https://github.com/kburson/aitm/actions/runs/52242967999/job/161556454049","name":"Measure tooling coverage","state":"SUCCESS","workflow":"Publish code coverage"},{"bucket":"pass","link":"https://github.com/kburson/aitm/actions/runs/52242968009/job/161556454619","name":"Core release checker fixtures","state":"SUCCESS","workflow":"Verify published Core"},{"bucket":"pass","link":"https://github.com/kburson/aitm/actions/runs/52242967974/job/161556453712","name":"history","state":"SUCCESS","workflow":"Private history"},{"bucket":"pass","link":"https://github.com/kburson/aitm/actions/runs/52242967914/job/161556453421","name":"tia","state":"SUCCESS","workflow":"Private TIA"},{"bucket":"pass","link":"https://github.com/kburson/aitm/actions/runs/52242967936/job/161556453582","name":"github-provider","state":"SUCCESS","workflow":"Private GitHub provider"},{"bucket":"pass","link":"https://github.com/kburson/aitm/actions/runs/52242968031/job/161556453855","name":"agent-cost","state":"SUCCESS","workflow":"Private Agent Cost"},{"bucket":"pass","link":"https://github.com/kburson/aitm/actions/runs/52242968094/job/161556455362","name":"Core release candidate","state":"SUCCESS","workflow":"Core release"},{"bucket":"skipping","link":"https://github.com/kburson/aitm/actions/runs/52242968009/job/161556457100","name":"Core hosted published-wheel qualification","state":"SKIPPED","workflow":"Verify published Core"},{"bucket":"skipping","link":"https://github.com/kburson/aitm/actions/runs/52242968009/job/161556456493","name":"Core released wheel (${{ matrix.host }})","state":"SKIPPED","workflow":"Verify published Core"}]
Full candidate diff
diff --git a/packages/aitm-core/src/aitm_core/delivery/aggregate_source.py b/packages/aitm-core/src/aitm_core/delivery/aggregate_source.py
index 50e0f74af..92335f584 100644
--- a/packages/aitm-core/src/aitm_core/delivery/aggregate_source.py
+++ b/packages/aitm-core/src/aitm_core/delivery/aggregate_source.py
@@ -290,14 +290,15 @@ def verify_aggregate_close_request(
         for row in rows
         if row.type == "core.outcome.recorded"
     )
+    manifest = None
     endpoint = datetime.fromisoformat(source.terminal.ts)
     if close.housekeeping:
         from datetime import UTC
 
         from aitm_core.housekeeping.routes import retained
 
-        record = retained(repo, after, close)
-        endpoint = datetime.fromtimestamp(record["scope"]["cutoff"] / 1000, UTC)
+        manifest = retained(repo, after, close)
+        endpoint = datetime.fromtimestamp(manifest["scope"]["cutoff"] / 1000, UTC)
     _, metric_reads = build_report(
         SimpleNamespace(
             story=close.story,
@@ -338,6 +339,13 @@ def verify_aggregate_close_request(
             *metric_reads,
         )
     )
+    if manifest is not None and "changes" in manifest:
+        from aitm_core.housekeeping.routes import manifest_path
+
+        path = manifest_path(close.story, close.operation)
+        raw = repo.read_blobs(after.tree, (path,))[path]
+        writes.insert(1, BlobWrite(path=path, content=raw))
+        reads = (*reads, ReadExpectation(path=path, digest=None))
     change = RelatedWriteSet(
         read_set=reads,
         writes=tuple(writes),
diff --git a/packages/aitm-core/src/aitm_core/housekeeping/routes.py b/packages/aitm-core/src/aitm_core/housekeeping/routes.py
index 0fb7ead3c..c713c905f 100644
--- a/packages/aitm-core/src/aitm_core/housekeeping/routes.py
+++ b/packages/aitm-core/src/aitm_core/housekeeping/routes.py
@@ -2,17 +2,20 @@
 
 import json
 from dataclasses import asdict, dataclass, replace
+from datetime import UTC, datetime
 from hashlib import sha256
 
 from aitm_core.machine.guards import GuardCall, GuardDecision
 from aitm_core.machine.housekeeping import CHECKS, READBACK
 from aitm_core.models.events import validate_envelope
-from aitm_core.models.operations import story_event_path
+from aitm_core.models.operations import BlobWrite, story_event_path
 from aitm_core.providers.housekeeping import Hold
 from aitm_core.providers.local import LocalProjection
 
 from .basis import Basis, local_basis
+from .model import Facts
 from .operations import Intent, digest, encode, reconcile, root
+from .rules import evaluate, fields, targets
 
 BLOCKED = "core.closeout.update-blocked"
 
@@ -170,6 +173,51 @@ class Traversal:
         self.results = []
         self.refresh = None
         self.terminal_required = False
+        self.batch = None
+        self.manifest = None
+        self.planned = {}
+
+    def _plan(self, call, updated):
+        """Check the entire proposed signoff before changing any project value."""
+        i = self.intent
+        names = fields(call.identifier, i.accepted, updated)
+        observations = {}
+        for target in targets(i.scope, i.accepted, names):
+            current = self.ports.housekeeping.observe(i.scope, target)
+            observations[target] = self.planned.get(target, current)
+        result = evaluate(call, Facts(i.scope, i.accepted, observations, updated))
+        for delta in result.proposals:
+            if (
+                delta.target.story != i.scope.story
+                or delta.target.field not in self.batch.fields
+            ):
+                raise Hold("unsupported signoff change")
+            observations[delta.target] = replace(delta.prior, value=delta.desired)
+        if result.proposals:
+            result = evaluate(call, Facts(i.scope, i.accepted, observations, updated))
+        if result.decision.status == "pass":
+            for delta in result.comparisons:
+                if (
+                    delta.target.field == CHECKS[call.identifier].target
+                    and delta.target.field in self.batch.fields
+                ):
+                    self.planned[delta.target] = observations[delta.target]
+            self.results.append(result)
+        return result.decision
+
+    def _apply_batch(self):
+        i = self.intent
+        self.batch.apply({t.field: ob.value for t, ob in self.planned.items()})
+        # Re-evaluate every slot from real readback, never seal a projection.
+        observations = {
+            delta.target: self.ports.housekeeping.observe(i.scope, delta.target)
+            for row in self.results
+            for delta in row.comparisons
+        }
+        report = reconcile(replace(i, retained=observations), self.ports, preview=True)
+        if not report.ok:
+            raise Hold(report.results[-1].decision.reason or "signoff readback failed")
+        self.results = list(report.results)
 
     def step(self, identifier, phase, *, projection=None):
         index = len(self.results)
@@ -181,6 +229,8 @@ class Traversal:
             for c in self.intent.calls[:index]
             if CHECKS[c.identifier].target
         )
+        if self.batch is not None:
+            return self._plan(call, updated)
         report = reconcile(
             replace(
                 projection or self.intent, calls=(call,), updated=updated, offset=index
@@ -194,6 +244,7 @@ class Traversal:
 
     def run(self):
         self.results.clear()
+        self.planned.clear()
         for call in self.intent.calls:
             decision = self.step(call.identifier, call.phase)
             if decision.status != "pass":
@@ -206,6 +257,8 @@ class Traversal:
             raise Hold("source evidence changed before commitment")
         if len(self.results) != len(i.calls):
             raise Hold("incomplete housekeeping traversal")
+        if self.batch is not None:
+            self._apply_batch()
         for result in self.results:
             for comparison in result.comparisons:
                 if (
@@ -238,6 +291,14 @@ class Traversal:
             results=[asdict(r) for r in self.results],
         )
         path = manifest_path(i.scope.story, i.operation)
+        if self.batch is not None:
+            record.update(
+                changes=self.batch.audit,
+                actor=i.journal.owner.actor.model_dump(mode="json"),
+                at=datetime.now(UTC).isoformat(),
+            )
+            self.manifest = BlobWrite(path=path, content=encode(record))
+            return digest(record)
         old = i.journal.read(path)
         if not old:
             i.journal.put(i.scope, path, record)
@@ -345,14 +406,13 @@ def start(request, journal, ports, registry, restricted=False):
 
 
 def retained(repo, snapshot, receipt):
-    """Verify both the original close parent and current immutable evidence."""
+    """Verify both the original close commit and current immutable evidence."""
     from aitm_core.store.git_backend import _record_path
 
     if receipt.housekeeping is None:
         return None
     origin = repo.record_origin(snapshot, _record_path(receipt.operation))
-    parent = repo.read_tree(repo.parent(origin))
-    for current in (parent, snapshot):
+    for current in (origin, snapshot):
         record = verify_manifest(
             lambda p: repo.read_blobs(current.tree, (p,))[p],
             receipt.story,
@@ -466,6 +526,8 @@ def close_route(
     route = start(
         replace(request, approval=approval), journal, ports, registry, recovery
     )
+    if route and route.terminal_required and not recovery:
+        route.batch = getattr(ports.housekeeping, "signoff_batch", None)
     return route
 
 
diff --git a/packages/aitm-core/src/aitm_core/machine/delivery_fence.py b/packages/aitm-core/src/aitm_core/machine/delivery_fence.py
index d47f7237c..e42b2bee6 100644
--- a/packages/aitm-core/src/aitm_core/machine/delivery_fence.py
+++ b/packages/aitm-core/src/aitm_core/machine/delivery_fence.py
@@ -119,10 +119,18 @@ def _closeout(
         return False
     close_path = _close_path(receipt.story, operation.operation_id)
     writes = {item.path: item.content for item in operation.change.writes}
-    if writes.get(close_path) != receipt.content or writes.keys() - {
-        close_path,
-        receipt.retro,
-    }:
+    from aitm_core.housekeeping.routes import manifest_path
+
+    allowed = {close_path, receipt.retro}
+    audit = manifest_path(receipt.story, receipt.operation)
+    if audit in writes:
+        if (
+            not writes[audit]
+            or sha256(writes[audit]).hexdigest() != receipt.housekeeping
+        ):
+            return False
+        allowed.add(audit)
+    if writes.get(close_path) != receipt.content or writes.keys() - allowed:
         return False
     if receipt.retro in writes:
         content = writes[receipt.retro]
diff --git a/packages/aitm-core/src/aitm_core/signoff.py b/packages/aitm-core/src/aitm_core/signoff.py
index aedfc8a31..27fc0f065 100644
--- a/packages/aitm-core/src/aitm_core/signoff.py
+++ b/packages/aitm-core/src/aitm_core/signoff.py
@@ -39,7 +39,7 @@ from aitm_core.models.attempts import (
     ClockChanged,
     Positive,
 )
-from aitm_core.models.common import CommandResult, LocalOutcome
+from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
 from aitm_core.models.events import DIGEST, validate_envelope
 from aitm_core.models.evidence import (
     ActionScope,
@@ -1229,6 +1229,14 @@ def _sign(view, retro: RetroInput, identity: str) -> tuple[OperationResult, bool
             registration = registry.resolve(identifier, placement="action").registration
             if registration is None:
                 raise SignoffRefused(f"Terminal action is unavailable: {identifier}.")
+            if registration == PROJECTION and traversal and traversal.batch is not None:
+                # The project has already been updated. Record the actual readback
+                # in this signoff instead of queuing a second projection audit.
+                from aitm_core.housekeeping.audit import audit
+
+                if not audit(traversal.intent.scope, traversal.ports).ok:
+                    raise ReviewUnavailable("Terminal project readback failed.")
+                continue
             if (
                 isinstance(registration, CapabilitySlot)
                 and registration.execution == "queued"
@@ -1331,6 +1339,9 @@ def _sign(view, retro: RetroInput, identity: str) -> tuple[OperationResult, bool
             recovery_work.plan.read,
         )
     writes = (BlobWrite(path=close_path, content=receipt.content),)
+    if traversal and traversal.manifest is not None:
+        writes = (*writes, traversal.manifest)
+        reads = (*reads, ReadExpectation(path=traversal.manifest.path, digest=None))
     if prior[retro.path] is None:
         writes = (*writes, BlobWrite(path=retro.path, content=retro.content))
     if (
@@ -1429,6 +1440,13 @@ def _sign(view, retro: RetroInput, identity: str) -> tuple[OperationResult, bool
         view.snapshot,
         ports=replace(view.authority.ports, write_authorization=authorize),
     )
+    if (
+        traversal
+        and traversal.batch is not None
+        and result.command.publication == PublicationOutcome.VERIFIED
+        and result.command.local == LocalOutcome.COMPLETED
+    ):
+        traversal.batch.published()
     if recovery:
         if result.reason is not None and result.command.local != LocalOutcome.COMPLETED:
             result = replace(
diff --git a/packages/aitm-core/tests/unit/test_epic_metrics.py b/packages/aitm-core/tests/unit/test_epic_metrics.py
index 467fc8e1e..2e1f4bac2 100644
--- a/packages/aitm-core/tests/unit/test_epic_metrics.py
+++ b/packages/aitm-core/tests/unit/test_epic_metrics.py
@@ -154,7 +154,7 @@ def test_close_receipt_can_pin_epic_report_without_changing_old_wire_shape():
     assert field.default is None and field.exclude_if(None)
 
 
-@pytest.mark.parametrize("enabled", [True, False])
+@pytest.mark.parametrize("enabled", [True, False, "batch"])
 def test_epic_signoff_uses_aggregate_evidence_without_an_attempt(
     context, monkeypatch, enabled
 ):
@@ -184,10 +184,18 @@ def test_epic_signoff_uses_aggregate_evidence_without_an_attempt(
         request.backend.snapshot(), (story_event_path(request.story),)
     )[story_event_path(request.story)]
     request = with_history(request, raw, **{metrics: prior_metrics})
+    batch = SimpleNamespace(fields=(), apply=Mock(), audit={}, published=Mock())
     if enabled:
         wf = request.profile
         states = tuple(
-            s.model_copy(update={"on_enter": (*s.on_enter, *IDS)})
+            s.model_copy(
+                update={
+                    "on_enter": (*s.on_enter, *IDS),
+                    "action": (signoff.PROJECTION.id,)
+                    if enabled == "batch"
+                    else s.action,
+                }
+            )
             if s.id == wf.lifecycle.terminal
             else s
             for s in wf.states
@@ -205,6 +213,10 @@ def test_epic_signoff_uses_aggregate_evidence_without_an_attempt(
             j = Journal(request.backend, view.snapshot, request.owner)
             t = traversal(IDS, b, j, s, base=BASE)
             t.intent = replace(t.intent, operation=identity)
+            if enabled == "batch":
+                t.batch = batch
+                for key in ("issue-closed", "board-terminal"):
+                    b.values[Target(S.repo, 1, key)] = Observation(True, "2")
             return t
 
         monkeypatch.setattr(routes, "close_route", route)
@@ -216,7 +228,11 @@ def test_epic_signoff_uses_aggregate_evidence_without_an_attempt(
     guard = Mock(return_value=GuardDecision("pass", "aggregate-required-scope-current"))
     monkeypatch.setattr(signoff, "evaluate_kind_guard", guard, raising=False)
     monkeypatch.setattr(signoff, "load_profile", lambda policy: request.profile)
-    monkeypatch.setattr(signoff, "load_extensions", lambda *a, **kw: request.registry)
+    registry = request.registry
+    if enabled == "batch":
+        registry = Mock()
+        registry.resolve.return_value.registration = signoff.PROJECTION
+    monkeypatch.setattr(signoff, "load_extensions", lambda *a, **kw: registry)
     captured = []
 
     def commit(installation, op, expected, ports):
@@ -322,6 +338,10 @@ def test_epic_signoff_uses_aggregate_evidence_without_an_attempt(
     assert replayed.snapshot == result.snapshot
     assert guard.call_count == 1
 
+    if enabled == "batch":
+        assert not captured[0][0].pending_actions
+        batch.apply.assert_called_once_with({})
+        batch.published.assert_not_called()  # Local commit without remote verification.
     assert len(captured) == 1
     _verify_native_aggregate(
         monkeypatch, request, repo, authority, captured[0], enabled
@@ -475,10 +495,15 @@ def _verify_native_aggregate(monkeypatch, request, repo, authority, captured, en
     assert len(record.guards) == 1
     path = _record_path(op.operation_id)
     manifest = manifest_path(request.story, op.operation_id)
-    assert all("housekeeping" not in r.path for r in op.change.read_set)
-    assert all("housekeeping" not in w.path for w in op.change.writes)
-    raw = request.backend.read(parent, (manifest,))[manifest]
-    assert bool(raw) == enabled
+    if enabled == "batch":
+        assert any(r.path == manifest and r.digest is None for r in op.change.read_set)
+        assert request.backend.read(parent, (manifest,))[manifest] is None
+        assert any(w.path == manifest for w in op.change.writes)
+    else:
+        assert all("housekeeping" not in r.path for r in op.change.read_set)
+        assert all("housekeeping" not in w.path for w in op.change.writes)
+        raw = request.backend.read(parent, (manifest,))[manifest]
+        assert bool(raw) == enabled
     terminal = next(
         e
         for e in source._events(
diff --git a/packages/aitm-core/tests/unit/test_housekeeping_routes.py b/packages/aitm-core/tests/unit/test_housekeeping_routes.py
index fd0c5ea4e..8ab38df6e 100644
--- a/packages/aitm-core/tests/unit/test_housekeeping_routes.py
+++ b/packages/aitm-core/tests/unit/test_housekeeping_routes.py
@@ -535,3 +535,45 @@ def test_each_failed_guard_prevents_terminal_seal(index):
     with pytest.raises(Hold, match="incomplete housekeeping traversal"):
         route.seal()
     assert not any(action == "write" for action, _ in board.calls)
+
+
+@pytest.mark.parametrize("fault", ["missing", "stale", "ignored", None])
+def test_signoff_batch_checks_children_before_writes_and_verifies_results(fault):
+    b, j = Board(), journal()
+    start = j.snapshot
+    actual = Target(S.repo, 1, "actual")
+    b.values = {Target(S.repo, 1, k): Observation(v, "1") for k, v in OBS.items()}
+    b.values[actual] = Observation(None, "0")
+    if fault in ("missing", "stale"):
+        child = () if fault == "missing" else ((2, "old", S.policy, True, ("size",)),)
+        b.values[Target(S.repo, 1, "child-housekeeping")] = Observation(child, "1")
+
+    writes = []
+
+    def apply(targets):
+        writes.append(targets)
+        if fault != "ignored":
+            b.values[actual] = Observation(targets["actual"], "2")
+
+    t = traversal(IDS, b, j, replace(S, kind="epic"))
+    t.batch = NS(
+        fields=("actual",),
+        apply=apply,
+        audit={"actual": {"before": None, "after": 1.5}},
+    )
+    decision = t.run()
+    if fault in ("missing", "stale"):
+        assert decision.status == "blocked" and not writes
+        return
+    assert decision.status == "pass" and not writes
+    if fault:
+        with pytest.raises(Hold):
+            t.seal()
+    else:
+        pin = t.seal()
+        assert len(writes) == 1
+        record = verify_manifest(
+            lambda _: t.manifest.content, 1, "op", pin, S.workflow, S.policy
+        )
+        assert len(record["results"]) == 14 and record["changes"] == t.batch.audit
+    assert j.snapshot == start
diff --git a/packages/aitm-github/CONNECTION.md b/packages/aitm-github/CONNECTION.md
index 8fb97f3ce..3749550c6 100644
--- a/packages/aitm-github/CONNECTION.md
+++ b/packages/aitm-github/CONNECTION.md
@@ -37,6 +37,8 @@ All action fields are covered by the schedule. Use the installed types for the e
 - `initialize` and `audit-field` require story, issue node, item, field (size or estimate), native value, publication, basis and expected status option. Explicit W approval for missing-only initialization must be bound as boolean true. Equal without claim means unchanged. A prior claim needs independent evidence. Never overwrite a conflict. Check both fields again after publication.
 - `pickup`, `test`, `promote`, `review.pass`, `deliver` and `signoff` supply the selected story, active binding, generation, session and exact phase inputs in `connection_session.Session.arguments`. Signoff and `audit` use the signed scope, issue, previous and terminal option IDs and configured ordered slots. Verify current captures, the actual manual PR and its CI, then Core's publication and terminal evidence. No automated PR or dependency mutation is supported.
 
+For `signoff`, leave schedule `effects` empty. The signed operation covers the full signoff. If interrupted, reuse the same workspace, operation and scope. AITM keeps the original values locally, applies only missing updates and records the verified changes with the terminal receipt in one commit.
+
 ## Stop conditions
 
 Read the Core result including pending actions. An HTTP response or process exit alone is insufficient. After any missing receipt, timeout, stale observation or unexpected writer, stop, preserve the journal and reconcile with independent current reads. Never clear a claim to retry. An unconditional Project change still risks an intervening human edit. Require a separately authorized single-writer window, paused competing writers and post-publication audit. No command here establishes deployment approval, readiness or real-world isolation.
diff --git a/packages/aitm-github/src/aitm_github/adoption.py b/packages/aitm-github/src/aitm_github/adoption.py
index f91bcaccb..16e2965c7 100644
--- a/packages/aitm-github/src/aitm_github/adoption.py
+++ b/packages/aitm-github/src/aitm_github/adoption.py
@@ -262,8 +262,16 @@ class Terminal:
     def apply(self, scope, delta, key):
         self.prepare_send(scope, delta)(key)
 
+    @property
+    def signoff_batch(self):
+        return self.host.batch if type(self.host) is Close else None
+
     def finish(self, scope, operation):
         self.require(scope, operation)
+        if self.signoff_batch is not None:
+            if self.signoff_batch.status != self.host.terminal:
+                self.host._ready()
+            return self.signoff_batch.finish()
 
         def state():
             values = []
diff --git a/packages/aitm-github/src/aitm_github/configured_board.py b/packages/aitm-github/src/aitm_github/configured_board.py
index 81ed1fe6c..27402cb89 100644
--- a/packages/aitm-github/src/aitm_github/configured_board.py
+++ b/packages/aitm-github/src/aitm_github/configured_board.py
@@ -131,9 +131,12 @@ class Board:
         return item
 
     def observe(self, item, key):
+        return self.value(item, key, self.state(item)[2])
+
+    def value(self, item, key, rows):
         d = self.route.destination
         f = d.binding(key)
-        row = self.state(item)[2].get(f.id)
+        row = rows.get(f.id)
         version = digest([item, f.id, row])
         if row is None:
             return Observation(() if key in ("blocked", "linked-pr") else None, version)
diff --git a/packages/aitm-github/src/aitm_github/configured_close.py b/packages/aitm-github/src/aitm_github/configured_close.py
index f9b57fc2e..d348bd6cb 100644
--- a/packages/aitm-github/src/aitm_github/configured_close.py
+++ b/packages/aitm-github/src/aitm_github/configured_close.py
@@ -18,6 +18,7 @@ class Close:
     native: object = field(repr=False)
     previous: str
     terminal: str
+    batch: object | None = None
 
     def __post_init__(self):
         d = self.board.route.destination
@@ -60,7 +61,10 @@ class Close:
     def resolve(self, request):
         require(self.route.destination.matches(request.installation))
         self.route.check()
-        self.board.state(self.scope.item)
+        if self.batch is None:
+            self.board.state(self.scope.item)
+        else:
+            self.batch.refresh()
         return self.native.resolve(request)
 
     def read(self, request, name):
@@ -115,14 +119,18 @@ class Close:
             "linked-pr",
         }:
             return self.native.observe(scope, target)
-        ob = self.board.observe(scope.item, name)
+        ob = (
+            self.batch.observe(name)
+            if self.batch is not None
+            else self.board.observe(scope.item, name)
+        )
         if name == "estimate":
             native = self.native.observe(scope, target)
             require(
                 native.complete and text(native.version) and native.value[0] == ob.value
             )
             return Observation(native.value, digest([native.version, ob.version]))
-        if self.claimed(name):
+        if self.batch is None and self.claimed(name):
             body = self.board.mutation(scope.item, name, ob.value)
             self.route.receipt(
                 self.key(name), "POST", "graphql", body, [scope.item, name, ob.value]
diff --git a/packages/aitm-github/src/aitm_github/connection.py b/packages/aitm-github/src/aitm_github/connection.py
index 20a95f4f0..ac771ac59 100644
--- a/packages/aitm-github/src/aitm_github/connection.py
+++ b/packages/aitm-github/src/aitm_github/connection.py
@@ -152,6 +152,8 @@ class Connection:
             or (s.parent is not None and positive(s.leaf) and s.leaf != s.parent)
         )
         self.local = local
+        self.signoff = isinstance(action, dict) and action.get("mode") == "signoff"
+        self._anchor = None
         self.schedule = s
         self.pin = s.pin(local)
         require(verify(local.keys.owner, "schedule", self.pin, signature))
@@ -196,7 +198,12 @@ class Connection:
 
     def installation(self):
         self._live()
-        return self.local.resolve()[0]
+        if not self.signoff:
+            return self.local.resolve()[0]
+        # One invocation has a single installation and a single publication.
+        if self._anchor is None:
+            self._anchor = self.local.resolve()[0]
+        return self._anchor
 
     def active(self, destination, operation, actor):
         self._live()
diff --git a/packages/aitm-github/src/aitm_github/connection_session.py b/packages/aitm-github/src/aitm_github/connection_session.py
index 1d0c1956d..1c76bd483 100644
--- a/packages/aitm-github/src/aitm_github/connection_session.py
+++ b/packages/aitm-github/src/aitm_github/connection_session.py
@@ -21,6 +21,7 @@ from aitm_core.models.attempts import SourceSnapshot
 from aitm_core.models.binding import StoryRef
 from aitm_core.models.operations import story_event_path
 from aitm_core.services import ServicePorts
+from aitm_core.setup.journal import state_directory
 from aitm_core.signoff import CloseReceipt, _close_path
 from aitm_core.store.workspace import Workspace
 from aitm_core.verification.capture import CaptureManifest, manifest_applicable
@@ -38,6 +39,7 @@ from . import _session, pickup
 from .configured import require, text
 from .configured_board import Board
 from .configured_close import Close
+from .signoff_batch import SignoffBatch
 from .source import digest, positive
 
 
@@ -85,7 +87,8 @@ class Native:
         )
         validate_slots(request.slots, self.session.action["slots"])
         self.request = request
-        self.accepted = self.facts()["accepted"]
+        self.snapshot = self.facts()
+        self.accepted = self.snapshot["accepted"]
         return s
 
     def read(self, request, name):
@@ -104,10 +107,7 @@ class Native:
         )
 
     def authenticate(self, receipt):
-        return (
-            self.read(self.request, receipt.field) == receipt
-            and self.facts()["accepted"] == self.accepted
-        )
+        return self.read(self.request, receipt.field) == receipt
 
     def observe(self, scope, target):
         require(
@@ -117,7 +117,7 @@ class Native:
         )
         if target.field == "signoff":
             return self.request.approval()
-        value = immutable(self.facts()["observed"][target.field])
+        value = immutable(self.snapshot["observed"][target.field])
         return Observation(value, digest([asdict(scope), target.field, value]))
 
     def drift_decisions(self, scope):
@@ -186,12 +186,32 @@ class Session:
                 scope.story == self.story
                 and scope.kind == ("epic" if self.story == s.parent else "story")
             )
+            board = Board(self.route, self.story, action["issue"])
+            batch = None
+            if self.mode == "signoff" and getattr(op, "signoff", False):
+                require(not s.effects)
+                pending = (
+                    state_directory(self.repo)
+                    / "signoff"
+                    / (digest(s.operation) + ".json")
+                )
+
+                def send(method, path, body):
+                    self.require_mounted()
+                    op.local.primary.request(
+                        self.route.actor, method, path, body, gate=self.require_mounted
+                    )
+
+                batch = SignoffBatch(
+                    board, scope, action["previous"], action["terminal"], pending, send
+                )
             self.close = Close(
-                Board(self.route, self.story, action["issue"]),
+                board,
                 scope,
                 Native(self, scope),
                 action["previous"],
                 action["terminal"],
+                batch,
             )
         else:
             require(
@@ -214,6 +234,8 @@ class Session:
 
     def authenticated(self):
         self.route.active()
+        if self.close is not None and self.close.batch is not None:
+            return True
         return self.matches(*self.route.operator.local.resolve())
 
     def matches(self, installation, policy):
diff --git a/packages/aitm-github/src/aitm_github/signoff_batch.py b/packages/aitm-github/src/aitm_github/signoff_batch.py
new file mode 100644
index 000000000..6218510ca
--- /dev/null
+++ b/packages/aitm-github/src/aitm_github/signoff_batch.py
@@ -0,0 +1,95 @@
+"""Reconcile signoff from current project values and one local before-image."""
+
+import json
+from dataclasses import asdict
+
+from aitm_core.store.gate import _atomic_write
+from aitm_core.store.state_filesystem import STATE_FILESYSTEM
+
+from .configured import require
+
+FIELDS = ("actual", "actual-coverage", "disposition", "cost")
+
+
+class SignoffBatch:
+    fields = FIELDS
+
+    def __init__(self, board, scope, previous, terminal, pending, send):
+        self.board = board
+        self.scope = scope
+        self.previous = previous
+        self.terminal = terminal
+        self.pending = pending
+        self.send = send
+        self.rows = None
+        self.audit = {}
+
+    def refresh(self):
+        issue, _, self.rows = self.board.state(self.scope.item)
+        self.closed = issue["state"] == "CLOSED"
+        self.status = self.observe("status").value
+        require(self.status in (self.previous, self.terminal))
+        require(not self.closed or issue["stateReason"] == "COMPLETED")
+        require(self.status != self.terminal or self.closed)
+
+    def observe(self, name):
+        if self.rows is None:
+            self.refresh()
+        return self.board.value(self.scope.item, name, self.rows)
+
+    def update(self, key, value):
+        body = self.board.mutation(self.scope.item, key, value)
+        self.send("POST", "graphql", body)
+
+    def apply(self, targets):
+        require(set(targets) <= set(FIELDS))
+        self.refresh()
+        current = {key: self.observe(key).value for key in targets}
+        try:
+            saved = json.loads(STATE_FILESYSTEM.read(self.pending))
+            require(
+                saved["scope"] == asdict(self.scope) and saved["targets"] == targets
+            )
+            before = saved["before"]
+        except FileNotFoundError:
+            require(not self.closed)
+            before = current
+            _atomic_write(
+                self.pending,
+                dict(scope=asdict(self.scope), before=before, targets=targets),
+            )
+        for key, value in targets.items():
+            if current[key] != value:
+                require(not self.closed and current[key] == before[key])
+                self.update(key, value)
+        self.refresh()
+        for key, value in targets.items():
+            actual = self.observe(key).value
+            require(actual == value)
+            self.audit[key] = dict(
+                before=before[key],
+                after=actual,
+                result="unchanged" if before[key] == actual else "updated",
+            )
+
+    def finish(self):
+        if not self.closed:
+            self.send(
+                "PATCH",
+                f"repos/{self.scope.repo}/issues/{self.scope.story}",
+                dict(state="closed", state_reason="completed"),
+            )
+            self.refresh()
+            require(self.closed)
+        if self.status != self.terminal:
+            self.update("status", self.terminal)
+            self.refresh()
+        require(self.closed and self.status == self.terminal)
+        self.audit["issue"] = dict(before="OPEN", after="COMPLETED", result="updated")
+        self.audit["status"] = dict(
+            before=self.previous, after=self.terminal, result="updated"
+        )
+        return True
+
+    def published(self):
+        STATE_FILESYSTEM.remove(self.pending, missing_ok=True)
diff --git a/packages/aitm-github/tests/test_connection_session.py b/packages/aitm-github/tests/test_connection_session.py
index 047a11cb5..96fd17fc7 100644
--- a/packages/aitm-github/tests/test_connection_session.py
+++ b/packages/aitm-github/tests/test_connection_session.py
@@ -10,6 +10,7 @@ from test_configured import terminal
 from aitm_github.adoption import authorized_session, runtime
 from aitm_github.configured_close import Close
 from aitm_github.connection_session import Session
+from aitm_github.signoff_batch import SignoffBatch
 
 
 def fixture(monkeypatch, mode="signoff"):
@@ -136,3 +137,75 @@ def test_merge_lease_and_revision(monkeypatch):
         request.inputs.review.review_id = "wrong"
         with pytest.raises(Hold):
             session.observe_ordinary_merge(request)
+
+
+def test_restart_after_second_field_and_completed_retry(tmp_path):
+    s, project, port = terminal()
+    sent = []
+    pending = tmp_path / "pending.json"
+
+    def write(*args):
+        project.exchange(project.d.primary, *args)
+        sent.append(args[1])
+        if len(sent) == 2:
+            raise TimeoutError
+
+    targets = {"actual": 0.25, "actual-coverage": "Verified", "disposition": "del"}
+
+    def attempt():
+        b = SignoffBatch(port.host.board, s, "d", "z", pending, write)
+        b.apply(targets)
+        return b
+
+    with pytest.raises(TimeoutError):
+        attempt()
+    assert len(sent) == 2 and pending.exists()
+    recovered = attempt()
+    assert len(sent) == 3
+    assert recovered.audit["actual"]["before"] is None
+    assert recovered.audit["actual-coverage"]["after"] == "Verified"
+    recovered.finish()
+    assert project.closed and len(sent) == 5
+    attempt().finish()
+    assert len(sent) == 5
+
+
+def test_ignored_field_prevents_closure(tmp_path):
+    s, project, port = terminal()
+    batch = SignoffBatch(
+        port.host.board, s, "d", "z", tmp_path / "pending.json", lambda *args: None
+    )
+    with pytest.raises(Hold):
+        batch.apply({"actual": 1.0})
+    assert not project.closed
+
+
+def test_only_verified_terminal_values_complete_projection(tmp_path):
+    from dataclasses import replace
+
+    from aitm_core.housekeeping.audit import audit
+    from aitm_core.services import ServicePorts
+
+    s, project, port = terminal()
+    sent = []
+
+    def send(*args):
+        sent.append(args)
+        if len(sent) == 1:
+            project.exchange(project.d.primary, *args)
+
+    batch = SignoffBatch(port.host.board, s, "d", "z", tmp_path / "pending.json", send)
+    port.host.native.drift_decisions = lambda scope: ()
+    host = replace(port, host=replace(port.host, batch=batch))
+    batch.apply({})
+    project.ready = True
+    with pytest.raises(Hold):
+        host.finish(s, host.operation)
+    assert project.closed and batch.status == "d"
+    batch.send = lambda *args: project.exchange(project.d.primary, *args)
+    assert host.finish(s, host.operation)
+    assert audit(s, ServicePorts(housekeeping=host)).ok
+    project.ready = False
+    assert host.finish(s, host.operation)
+    batch.published()
+    assert not batch.pending.exists()
Supporting final sources
"""Adapt signed native housekeeping inputs to a configured Project and issue."""

from dataclasses import asdict, dataclass, field

from aitm_core.housekeeping.model import Observation, Scope
from aitm_core.housekeeping.rules import identical
from aitm_core.providers.housekeeping import Claim

from .configured import require, text
from .configured_board import Board
from .source import digest


@dataclass(frozen=True)
class Close:
    board: Board
    scope: Scope
    native: object = field(repr=False)
    previous: str
    terminal: str
    batch: object | None = None

    def __post_init__(self):
        d = self.board.route.destination
        s = self.scope
        require(s.mode == "hosted" and s.outcome == "delivered" and text(s.item))
        require(
            (s.installation, s.repo, s.project, s.policy, s.workflow, s.story)
            == (
                d.installation,
                d.repository,
                d.project,
                d.policy,
                d.workflow,
                self.board.story,
            )
        )
        ids = dict(d.binding("status").options).values()
        require(
            self.previous != self.terminal
            and self.previous in ids
            and self.terminal in ids
        )

    @property
    def route(self):
        return self.board.route

    @property
    def operation(self):
        return self.route.operation

    def authorized(self, scope, operation):
        self.route.active()
        return (
            scope == self.scope
            and operation == self.operation
            and self.native.authorized(scope, operation) is True
        )

    def resolve(self, request):
        require(self.route.destination.matches(request.installation))
        self.route.check()
        if self.batch is None:
            self.board.state(self.scope.item)
        else:
            self.batch.refresh()
        return self.native.resolve(request)

    def read(self, request, name):
        return self.native.read(request, name)

    def authenticate(self, receipt):
        return self.native.authenticate(receipt)

    def validate(self, basis):
        if "options" in basis.accepted:
            choices = [
                v for k, v in basis.accepted["options"] if k == self.scope.outcome
            ]
            require(
                len(choices) == 1
                and choices[0]
                in dict(self.route.destination.binding("disposition").options).values()
            )

    def drift_decisions(self, scope):
        return self.native.drift_decisions(scope)

    def key(self, name):
        return ["close", asdict(self.scope), self.operation, name]

    def claimed(self, name):
        return (
            self.route.operator.lookup(self.route.claim_key(self.key(name))) is not None
        )

    def observe(self, scope, target):
        require(self.authorized(scope, self.operation))
        require((target.authority, target.story) == (scope.repo, scope.story))
        name = target.field
        if name == "issue-closed":
            issue = self.board.state(scope.item)[0]
            closed = issue["state"] == "CLOSED"
            require(not closed or issue["stateReason"] == "COMPLETED")
            return Observation(closed, digest([issue["id"], closed]))
        if name == "board-terminal":
            status = self.board.observe(scope.item, "status")
            require(status.value in (self.previous, self.terminal))
            return Observation(status.value == self.terminal, status.version)
        if name not in {
            "size",
            "estimate",
            "actual",
            "actual-coverage",
            "cost",
            "disposition",
            "blocked",
            "linked-pr",
        }:
            return self.native.observe(scope, target)
        ob = (
            self.batch.observe(name)
            if self.batch is not None
            else self.board.observe(scope.item, name)
        )
        if name == "estimate":
            native = self.native.observe(scope, target)
            require(
                native.complete and text(native.version) and native.value[0] == ob.value
            )
            return Observation(native.value, digest([native.version, ob.version]))
        if self.batch is None and self.claimed(name):
            body = self.board.mutation(scope.item, name, ob.value)
            self.route.receipt(
                self.key(name), "POST", "graphql", body, [scope.item, name, ob.value]
            )
        return ob

    def _request(self, scope, delta):
        require(self.authorized(scope, self.operation))
        name = delta.target.field
        require(name in ("actual", "actual-coverage", "cost", "disposition"))
        prior = self.observe(scope, delta.target)
        require(prior == delta.prior and identical(prior.value, delta.prior.value))
        body = self.board.mutation(scope.item, name, delta.desired)
        return self.key(name), asdict(prior), "POST", "graphql", body

    def pre_send(self, scope, delta):
        self.route._prepare(*self._request(scope, delta), exclusive=True)
        return True

    def prepare_send(self, scope, delta):
        args = self._request(scope, delta)
        self.route._prepare(*args, exclusive=True)

        def send(claim):
            require(type(claim) is Claim)
            claim.consume(scope, delta)

            def prior():
                require(self.authorized(scope, self.operation))
                return asdict(self.board.observe(scope.item, delta.target.field))

            self.route._send(*args, prior, exclusive=True)

        return send

    def _closure(self, name):
        s = self.scope
        if name == "issue":
            return (
                "PATCH",
                f"repos/{s.repo}/issues/{s.story}",
                dict(state="closed", state_reason="completed"),
            )
        return "POST", "graphql", self.board.mutation(s.item, "status", self.terminal)

    def _state(self, scope, operation):
        require(self.authorized(scope, operation))
        issue, item, _ = self.board.state(scope.item)
        status = self.board.observe(item, "status")
        require(status.value in (self.previous, self.terminal))
        closed = issue["state"] == "CLOSED"
        done = status.value == self.terminal
        require(not done or closed)
        if closed:
            require(issue["stateReason"] == "COMPLETED")
            self.route.receipt(
                self.key("issue"),
                *self._closure("issue"),
                [self.board.issue, "COMPLETED"],
            )
        if done:
            self.route.receipt(
                self.key("status"), *self._closure("status"), [item, self.terminal]
            )
        return closed, done, status.version

    def confirmed(self, scope, operation):
        return self._state(scope, operation)[1]

    def pending(self, scope, operation):
        require(self.authorized(scope, operation))
        return self.claimed("issue") or self.claimed("status")

    def _ready(self):
        require(
            self.route.read(
                (
                    "terminal-ready",
                    asdict(self.scope),
                    self.board.issue,
                    self.previous,
                    self.terminal,
                )
            )
            is True
        )

    def _prior(self, name):
        closed, done, version = self._state(self.scope, self.operation)
        require(not done and closed == (name == "status"))
        self._ready()
        return [closed, self.previous, version]

    def advance(self, scope, operation):
        require(self.authorized(scope, operation))
        before = self._prior("issue")
        self.route._prepare(
            self.key("status"),
            [True, *before[1:]],
            *self._closure("status"),
            exclusive=True,
        )
        self.route._send(
            self.key("issue"),
            before,
            *self._closure("issue"),
            lambda: self._prior("issue"),
            exclusive=True,
        )
        return self.probe(scope, operation)

    def probe(self, scope, operation):
        closed, done, _ = self._state(scope, operation)
        if not closed or done or self.claimed("status"):
            return done
        # The first effect has independent confirmation. Only an entirely
        # unsent second effect can proceed under a fresh permit.
        require(self.claimed("issue"))
        self.route._send(
            self.key("status"),
            self._prior("status"),
            *self._closure("status"),
            lambda: self._prior("status"),
            exclusive=True,
        )
        return self.confirmed(scope, operation)
"""One independently read GitHub issue and its configured Project membership."""

from dataclasses import dataclass
from math import isfinite

from aitm_core.providers.housekeeping import Observation

from .configured import Route, require, text
from .project import SET
from .projection_reader import _ADMIT
from .source import digest, positive

_SELECT = """mutation Select($issue:ID!,$field:ID!,$option:ID!){
 setIssueFieldValue(input:{issueId:$issue,issueFields:[{fieldId:$field,singleSelectOptionId:$option}]}){issue{id}}}"""

_ITEM = """query ConfiguredIssue($owner:String!,$repo:String!,$number:Int!){
 viewer{databaseId}
 repository(owner:$owner,name:$repo){databaseId nameWithOwner issue(number:$number){
 id number state stateReason projectItems(first:100,includeArchived:true){totalCount pageInfo{hasNextPage} nodes{
 id isArchived project{id} fieldValues(first:100){totalCount pageInfo{hasNextPage} nodes{
 __typename
 ...on ProjectV2ItemFieldPullRequestValue{field{...on ProjectV2FieldCommon{id}} pullRequests(first:32){totalCount pageInfo{hasNextPage} nodes{number repository{databaseId}}}}
 ...on ProjectV2ItemIssueFieldValue{field{...on ProjectV2FieldCommon{id}} issueFieldValue{...on IssueFieldSingleSelectValue{id name optionId field{...on IssueFieldSingleSelect{id fullDatabaseId name options{id name}}}}}}
 ...on ProjectV2ItemFieldSingleSelectValue{optionId name updatedAt field{...on ProjectV2FieldCommon{id}}}
 ...on ProjectV2ItemFieldNumberValue{number updatedAt field{...on ProjectV2FieldCommon{id}}}
 ...on ProjectV2ItemFieldTextValue{text updatedAt field{...on ProjectV2FieldCommon{id}}}
 }}}}}}}
"""


def nodes(page):
    rows = page["nodes"]
    require(
        page["pageInfo"]["hasNextPage"] is False
        and type(rows) is list
        and type(page["totalCount"]) is int
        and len(rows) == page["totalCount"]
    )
    return rows


def snapshot(route, story):
    d = route.destination
    require(positive(story))
    owner, repo = d.repository.split("/")
    result = route.read(
        (
            "graphql",
            dict(query=_ITEM, variables=dict(owner=owner, repo=repo, number=story)),
        )
    )
    require(not result.get("errors"))
    data = result["data"]
    r = data["repository"]
    require(
        positive(data["viewer"]["databaseId"])
        and positive(r["databaseId"])
        and data["viewer"]["databaseId"] == d.reader
        and r["databaseId"] == d.repository_id
        and r["nameWithOwner"] == d.repository
    )
    issue = r["issue"]
    require(
        positive(issue["number"])
        and text(issue["id"])
        and issue["number"] == story
        and issue["state"] in ("OPEN", "CLOSED")
    )
    matches = [
        i for i in nodes(issue["projectItems"]) if i["project"]["id"] == d.project
    ]
    require(len(matches) <= 1)
    if not matches:
        return issue, None, {}
    item = matches[0]
    require(item["isArchived"] is False and text(item["id"]))
    values = {}
    for row in nodes(item["fieldValues"]):
        if row.get("__typename") in {
            "ProjectV2ItemFieldPullRequestValue",
            "ProjectV2ItemIssueFieldValue",
            "ProjectV2ItemFieldSingleSelectValue",
            "ProjectV2ItemFieldNumberValue",
            "ProjectV2ItemFieldTextValue",
        }:
            require("field" in row)
        if "field" in row:
            fid = row["field"]["id"]
            require(text(fid) and fid not in values)
            values[fid] = row
    return issue, item["id"], values


def issue_options(route, f):
    _, item, values = snapshot(route, f.witness)
    require(text(item))
    field = values[f.id]["issueFieldValue"]["field"]
    require(field["id"] == f.issue_field)
    return field["options"]


@dataclass(frozen=True)
class Board:
    route: Route
    story: int
    issue: str

    def state(self, item=None):
        issue, current, values = snapshot(self.route, self.story)
        require(issue["id"] == self.issue and (item is None or current == item))
        return issue, current, values

    def join(self):
        self.route.check()
        key = ["member", self.issue]
        body = dict(
            query=_ADMIT,
            variables=dict(project=self.route.destination.project, content=self.issue),
        )

        def prior():
            issue, current, _ = self.state()
            require(issue["state"] == "OPEN")
            return [issue["id"], current]

        if prior()[1] is None:
            self.route._send(key, [self.issue, None], "POST", "graphql", body, prior)
        item = prior()[1]
        require(text(item))
        self.route.receipt(key, "POST", "graphql", body, item)
        return item

    def observe(self, item, key):
        return self.value(item, key, self.state(item)[2])

    def value(self, item, key, rows):
        d = self.route.destination
        f = d.binding(key)
        row = rows.get(f.id)
        version = digest([item, f.id, row])
        if row is None:
            return Observation(() if key in ("blocked", "linked-pr") else None, version)
        if f.kind == "SINGLE_SELECT":
            if f.issue_field:
                row = row["issueFieldValue"]
                require(row["field"]["id"] == f.issue_field)
            value = row["optionId"]
            require(value in dict(f.options).values())
            if key == "size":
                value = next(n for n, v in f.options if v == value)
        elif f.kind == "NUMBER":
            value = row["number"]
            require(type(value) in (int, float) and isfinite(value))
        elif f.kind == "LINKED_PULL_REQUESTS":
            prs = nodes(row["pullRequests"])
            require(
                all(
                    p["repository"]["databaseId"] == d.repository_id
                    and positive(p["number"])
                    for p in prs
                )
            )
            value = tuple(sorted(p["number"] for p in prs))
            require(len(value) == len(set(value)))
        else:
            value = row["text"]
            require(text(value))
            # No mixed-owner or unknown blockers in the first cycle.
            require(key != "blocked")
        return Observation(value, version)

    def mutation(self, item, key, value):
        d = self.route.destination
        f = d.binding(key)
        args = dict(project=d.project, item=item, field=f.id)
        if key in ("status", "disposition"):
            require(value in dict(f.options).values())
            if f.issue_field:
                return dict(
                    query=_SELECT,
                    variables=dict(issue=self.issue, field=f.issue_field, option=value),
                )
            args["value"] = dict(singleSelectOptionId=value)
        elif key in ("actual", "cost"):
            require(type(value) in (float, int) and isfinite(value) and value >= 0)
            args["value"] = dict(number=value)
        else:
            require(key == "actual-coverage" and value in ("Verified", "Partial"))
            args["value"] = dict(text=value)
        return dict(query=SET, variables=args)

    def transition(self, item, prior, desired):
        self.route.check()
        require(text(item) and prior != desired)
        key = ["status", self.issue, item, self.route.operation]
        body = self.mutation(item, "status", desired)

        def current():
            require(self.state(item)[0]["state"] == "OPEN")
            return self.observe(item, "status")

        before = current()
        if before.value != desired:
            require(before.value == prior)
            self.route._send(
                key,
                [prior, before.version],
                "POST",
                "graphql",
                body,
                lambda: [(obs := current()).value, obs.version],
                exclusive=True,
            )
        require(current().value == desired)
        self.route.receipt(key, "POST", "graphql", body, [item, desired])
"""Typed Core access for one signed phase. Core still evaluates every guard."""

from dataclasses import asdict
from datetime import UTC, datetime

import rfc8785
from aitm_core.delivery.observe import DeliveryObservation
from aitm_core.delivery.remote import OrdinaryMergeReceipt
from aitm_core.events import core_reducers, fold
from aitm_core.housekeeping.drift import Decision
from aitm_core.housekeeping.hosted import Receipt
from aitm_core.housekeeping.model import Observation, Scope, Target
from aitm_core.housekeeping.routes import verify_manifest
from aitm_core.machine.housekeeping import CHECKS
from aitm_core.managed.lifecycle_runtime import (
    HostedPhaseInvocation,
    HostedPhaseRequest,
    ManagedLifecycleAccess,
)
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.binding import StoryRef
from aitm_core.models.operations import story_event_path
from aitm_core.services import ServicePorts
from aitm_core.setup.journal import state_directory
from aitm_core.signoff import CloseReceipt, _close_path
from aitm_core.store.workspace import Workspace
from aitm_core.verification.capture import CaptureManifest, manifest_applicable
from aitm_core.verification.guards import (
    CandidateVerification,
    HostedCandidate,
    LocalCandidateProof,
    VerificationBasis,
    current_attempt,
    latest_managed_pre_push,
)
from aitm_core.verification.receipts import read_retained_capture

from . import _session, pickup
from .configured import require, text
from .configured_board import Board
from .configured_close import Close
from .signoff_batch import SignoffBatch
from .source import digest, positive


def validate_slots(slots, expected):
    require(
        len(slots) == len(CHECKS)
        and {name for _, name in slots} == set(CHECKS)
        and all(phase in ("onExit", "onEnter") for phase, _ in slots)
        and digest(slots) == digest(expected)
    )


def immutable(value):
    return tuple(map(immutable, value)) if isinstance(value, list) else value


class Native:
    """Bind verifier facts to the actual Core housekeeping request."""

    def __init__(self, session, scope):
        self.session = session
        self.scope = scope
        self.request = None

    def authorized(self, scope, operation):
        self.session.require_mounted()
        return self.scope == scope and operation == self.session.route.operation

    def facts(self):
        require(self.request is not None)
        return self.session.route.read(
            ("native", asdict(self.scope), self.request.slots)
        )

    def resolve(self, request):
        s = self.scope
        require(
            self.authorized(s, request.operation)
            and request.outcome == s.outcome == "delivered"
            and request.life.story_id == s.story
            and request.policy == s.policy
            and request.retro.digest == s.evidence
            and request.generation == s.generation
            and not request.reversal
        )
        validate_slots(request.slots, self.session.action["slots"])
        self.request = request
        self.snapshot = self.facts()
        self.accepted = self.snapshot["accepted"]
        return s

    def read(self, request, name):
        require(
            request is self.request and self.authorized(self.scope, request.operation)
        )
        if name == "exceptions" and name not in self.accepted:
            return None
        value = immutable(self.accepted[name])
        return Receipt(
            self.scope,
            request.operation,
            name,
            value,
            digest([asdict(self.scope), request.operation, name, value]),
        )

    def authenticate(self, receipt):
        return self.read(self.request, receipt.field) == receipt

    def observe(self, scope, target):
        require(
            self.authorized(scope, self.session.route.operation)
            and target.authority == scope.repo
            and target.story == scope.story
        )
        if target.field == "signoff":
            return self.request.approval()
        value = immutable(self.snapshot["observed"][target.field])
        return Observation(value, digest([asdict(scope), target.field, value]))

    def drift_decisions(self, scope):
        session = self.session
        require(self.authorized(scope, session.route.operation))
        if session.mode != "audit":
            return ()
        record, pin, tip = session.manifest()
        fields = {"status": session.close.terminal}
        for row in record["results"]:
            for delta in row["comparisons"]:
                key = delta["target"]["field"]
                if key in {
                    "actual",
                    "actual-coverage",
                    "disposition",
                    "cost",
                    "size",
                    "estimate",
                    "linked-pr",
                    "blocked",
                }:
                    value = immutable(delta["desired"])
                    if key == "estimate":
                        value = value[0]
                    require(fields.setdefault(key, value) == value)
        require(len(fields) == 9)
        result = []
        for key, value in fields.items():
            expected = Observation(value, pin)
            live = session.close.board.observe(scope.item, key)
            result.append(
                Decision(
                    scope,
                    Target(scope.repo, scope.story, key),
                    expected,
                    expected,
                    live,
                    str(session.route.destination.reader),
                    tip,
                    session.route.operation,
                    datetime.now(UTC).isoformat(),
                )
            )
        return tuple(result)


class Session:
    def __init__(self, op, action):
        self.route = op.route
        self.mode = action["mode"]
        self.story = action["story"]
        self.action = action
        self.close = None
        s = op.schedule
        require(
            s.leaf is not None
            and positive(self.story)
            and self.story in (s.parent, s.leaf)
        )
        self.anchor, self.policy = op.local.resolve()
        self.repo = self.anchor.repository
        if self.mode in ("signoff", "audit"):
            scope = Scope(**action["scope"])
            require(
                scope.story == self.story
                and scope.kind == ("epic" if self.story == s.parent else "story")
            )
            board = Board(self.route, self.story, action["issue"])
            batch = None
            if self.mode == "signoff" and getattr(op, "signoff", False):
                require(not s.effects)
                pending = (
                    state_directory(self.repo)
                    / "signoff"
                    / (digest(s.operation) + ".json")
                )

                def send(method, path, body):
                    self.require_mounted()
                    op.local.primary.request(
                        self.route.actor, method, path, body, gate=self.require_mounted
                    )

                batch = SignoffBatch(
                    board, scope, action["previous"], action["terminal"], pending, send
                )
            self.close = Close(
                board,
                scope,
                Native(self, scope),
                action["previous"],
                action["terminal"],
                batch,
            )
        else:
            require(
                self.story == s.leaf
                and self.mode in ("pickup", "test", "promote", "review.pass", "deliver")
            )
        if self.mode != "audit":
            self.lease = Workspace(self.anchor).lookup(StoryRef(story=self.story))
            require(
                self.lease.active
                and (self.lease.identity, self.lease.generation, self.lease.session)
                == (action["binding"], action["generation"], action["session"])
            )
            if self.close:
                require(self.close.scope.generation == self.lease.generation)
        self.route.check()
        require(
            self.route.read(("phase", op.pin, s.basis, self.story, self.mode)) is True
        )

    def authenticated(self):
        self.route.active()
        if self.close is not None and self.close.batch is not None:
            return True
        return self.matches(*self.route.operator.local.resolve())

    def matches(self, installation, policy):
        return (
            installation.store == self.anchor.store
            and self.route.destination.matches(installation)
            and policy.source == self.policy.source
            and policy.workflow.digest == self.policy.workflow.digest
            and policy.revision == self.policy.revision
        )

    def require_mounted(self):
        require(_session.get() is self and self.authenticated())

    def arguments(self):
        self.require_mounted()
        a = self.action
        n = str(self.story)
        if self.mode == "audit":
            return ["actions", "retry", n, self.route.operation, *a["action_args"]]
        flags = [
            "--binding",
            self.lease.identity,
            "--generation",
            str(self.lease.generation),
            "--session",
            self.lease.session,
        ]
        if self.mode == "signoff":
            return [
                "signoff",
                n,
                *flags,
                "--retro",
                a["retro"],
                "--confidence",
                str(a["confidence"]),
            ]
        if self.mode == "pickup":
            return ["managed", "pickup", n, *flags, "--target", a["target"]]
        if self.mode == "test":
            return ["test", n, *flags]
        if self.mode == "promote":
            return ["promote", n, *flags, "--target", a["target"]]
        if self.mode == "review.pass":
            return [
                "review",
                "pass",
                "--story",
                n,
                *flags,
                "--evidence",
                a["evidence"],
                "--identity-map",
                a["identities"],
            ]
        return [
            "deliver",
            "--story",
            n,
            *flags,
            "--merge-base",
            a["base"],
            "--method",
            "merge",
            "--review",
            a["review"],
        ]

    def pickup_grant(self, request):
        self.require_mounted()
        require(
            self.mode == "pickup"
            and request.story == self.story
            and request.binding == self.lease.identity
            and request.generation == self.lease.generation
            and request.session == self.lease.session
        )
        raw = self.route.read(("pickup-grant", request.model_dump(mode="json")))
        return pickup.Grant.model_validate_json(rfc8785.dumps(raw))

    def observe_pickup(self, request):
        grant = request.grant
        require(
            self.pickup_grant(grant.request) == grant
            and self.route.read(
                ("pickup", grant.model_dump(mode="json"), request.intent.digest)
            )
            is True
        )
        return pickup.Receipt(grant=grant, intent_digest=request.intent.digest)

    def candidate_ports(self):
        def hosted():
            self.require_mounted()
            row = self.route.read(
                ("candidate", self.story, self.lease.attempt, self.lease.generation)
            )
            require(positive(row["number"]) and row["passed"] is True)
            return HostedCandidate(
                self.anchor.code_repository,
                row["number"],
                self.route.destination.code_ref,
                row["base"],
                SourceSnapshot.model_validate(row["source"]),
                SourceSnapshot.model_validate(row["tested"]),
            )

        def execution(snapshot):
            path = story_event_path(self.story)
            data = self.repo.read_blobs(snapshot.tree, (path,))[path]
            state = fold(data.splitlines(keepends=True), core_reducers())
            attempt = current_attempt(state)
            require(
                attempt is not None
                and (attempt.binding, attempt.generation, attempt.started.attempt)
                == (self.lease.identity, self.lease.generation, self.lease.attempt)
            )
            run = latest_managed_pre_push(attempt)
            require(
                run is not None
                and run.phase == "finished"
                and run.outcome == "passed"
                and bool(run.proof)
            )
            raw = read_retained_capture(
                self.repo, run, story=self.story, policy=self.policy.source.digest
            )
            require(
                bool(raw)
                and manifest_applicable(
                    self.anchor,
                    self.lease,
                    self.policy,
                    CaptureManifest.model_validate_json(raw),
                )
            )
            return run, not state.domains["lifecycle"].relationships.children

        def basis(call):
            run, ready = execution(call.snapshot)
            observed = hosted()
            require(run.candidate.source == observed.source)
            return VerificationBasis(
                self.story,
                self.lease.attempt,
                self.lease.generation,
                run.candidate,
                self.policy.source.digest,
                "story-tagged",
                ready,
                observed,
            )

        def local(current):
            run, _ = execution(self.repo.tip())
            require(current.candidate == run.candidate)
            return LocalCandidateProof(
                self.story,
                self.lease.attempt,
                self.lease.generation,
                run.candidate,
                self.policy.source.digest,
                run.outcome,
            )

        def observe(expected):
            actual = hosted()
            require(actual == expected)
            return actual, "passed"

        return ServicePorts(
            candidate_verification=CandidateVerification(basis, local, observe)
        )

    def phase(self, req):
        self.require_mounted()
        require(
            self.mode in ("signoff", "test", "review.pass", "promote")
            and req
            == HostedPhaseRequest(
                self.mode,
                self.story,
                self.lease.identity,
                self.lease.generation,
                self.lease.session,
            )
        )
        access = ManagedLifecycleAccess(
            self.anchor,
            self.story,
            self.lease.session,
            self.mode,
            binding=self.lease.identity,
            generation=self.lease.generation,
        )
        ports = (
            ServicePorts()
            if self.mode in ("test", "signoff")
            else self.candidate_ports()
        )
        return HostedPhaseInvocation(access, ports)

    def handoff(self, req):
        return (
            self.mode == "signoff"
            and self.phase(req) is not None
            and type(self.close) is Close
        )

    def coordinator(self, req):
        require(self.handoff(req))
        return self.close

    def observe_ordinary_merge(self, request):
        self.require_mounted()
        require(
            self.mode == "deliver"
            and request.matches(self.anchor, self.policy)
            and (request.binding, request.generation, request.session)
            == (self.lease.identity, self.lease.generation, self.lease.session)
            and request.planning == self.repo.tip().revision
            and request.inputs.review.story == self.story
            and request.inputs.review.review_id == self.action["review"]
            and request.inputs.previous_target == self.action["base"]
        )
        fact = self.route.read(
            (
                "merge",
                request.operation_id,
                request.inputs.review.reviewed.head,
                request.inputs.previous_target,
                request.planning,
            )
        )
        refs = tuple(fact[key] for key in ("merge", "review", "ci"))
        require(all(map(text, refs)) and len(set(refs)) == 3)
        return OrdinaryMergeReceipt(
            operation_id=request.operation_id,
            observation=DeliveryObservation(
                target=request.inputs.target,
                previous=request.inputs.previous_target,
                result=fact["result"],
                method="merge",
                authority=self.anchor.code_remote,
                proof_refs=refs,
            ),
        )

    def manifest(self):
        self.require_mounted()
        require(self.mode == "audit")
        tip = self.repo.tip()
        d = self.route.destination
        op = self.route.operation

        def blob(path):
            return self.repo.read_blobs(tip.tree, (path,))[path]

        close = CloseReceipt.model_validate_json(blob(_close_path(self.story, op)))
        require(close.story == self.story and close.operation == op)
        record = verify_manifest(
            blob, self.story, op, close.housekeeping, d.workflow, d.policy
        )
        validate_slots(record["slots"], self.action["slots"])
        require(
            Scope(**record["scope"]) == self.close.scope
            and self.route.read(
                ("published", tip.revision, self.story, op, close.housekeeping)
            )
            is True
        )
        return record, close.housekeeping, tip.revision

    def published(self, story):
        require(
            story == self.story
            and self.verify_publication(self.close.scope, self.route.operation)
        )
        return self.route.operation, self.close

    def verify_publication(self, scope, operation):
        self.manifest()
        return (
            scope == self.close.scope
            and operation == self.route.operation
            and self.close.confirmed(scope, operation)
        )
"""Read-only comparison of native authority and external closure signals."""

from aitm_core.machine.guards import GuardDecision
from aitm_core.services import ServicePorts

from .model import Delta, Result, Scope, Target
from .operations import Report


def audit(scope: Scope, ports: ServicePorts) -> Report:
    expected = scope.outcome not in ("open", "reopened")
    results = []
    for field in ("issue-closed", "board-terminal"):
        target = Target(scope.repo, scope.story, field)
        code = f"housekeeping.audit.{field}"
        try:
            if ports.housekeeping is None:
                raise ValueError("missing provider")
            obs = ports.housekeeping.observe(scope, target)
            if not obs.complete or not obs.version or type(obs.value) is not bool:
                raise ValueError("partial observation")
        except (ValueError, KeyError, OSError) as exc:
            results.append(
                Result(
                    GuardDecision(
                        "unavailable",
                        code,
                        f"{field} unavailable: {exc}. repair: restore provider access",
                    )
                )
            )
            continue
        decision = (
            GuardDecision("pass", code)
            if obs.value == expected
            else GuardDecision(
                "blocked",
                code,
                f"{field} expected {expected}, observed {obs.value}. repair: reconcile external status against native authority",
            )
        )
        results.append(Result(decision, (Delta(target, obs, expected),)))
    reader = getattr(ports.housekeeping, "drift_decisions", None)
    if callable(reader):
        results.extend(warnings(reader(scope)))
    return Report(tuple(results))


def warnings(rows):

    for row in rows:
        status = row.classify()
        if status not in ("agreement", "pending", "initial"):
            yield Result(
                GuardDecision(
                    "unavailable" if status == "unavailable" else "blocked",
                    "housekeeping.audit." + row.target.field,
                    row.warning(),
                )
            )
Give dated verdict ACCEPT or REVISE for base 85d27e75b21e2d9699ecb0638f89b1a813a40bdc head eefc8a5f3184b888149f6357fcec4cede432e48c tree f3af000e920be0f2dbacbd9f5c8b2c68da22e7f3. Give blocking findings with IDs, locations and reproducible failures or explicitly none. Separate optional advice. Confirm END-1477. END-1477
