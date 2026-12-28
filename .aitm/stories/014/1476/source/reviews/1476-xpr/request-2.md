Formal off-platform independent XPR Grok 4.7 High for Codex-authored kburson/aitm #1476 PR #1477 round 2. UTC 2026-12-28T07:40:00Z. Review for compliance, correctness, regressions and test quality on trunk base 85d27e75b21e2d9699ecb0638f89b1a813a40bdc head 19986c1ed50bb8c3f3fe217f0654d2958fb6b8da tree 2a4999c8c80a99f10338516c53819d37dae30c92. No tools, network, delegation or changes. Owner-approved story, design and test scope follows.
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
900002 audit fields ['actual', 'actual-coverage', 'cost', 'disposition', 'issue', 'status'] terminal results {'after': 'COMPLETED', 'before': 'OPEN', 'result': 'updated'} {'after': '98236657', 'before': '4cc61d42', 'result': 'updated'}
900002 done delivered 14 ordered checks passed, CLOSED, Done, 6 provider writes verified, 0 pending, 1 commit 41fdc2302344d5bab06570a802b8bfac2ebb99c3
operation closeout-fb755fb888ede4050312101108325fa90ffac940b8fa2963819ba610fa6d8ea4 audit 9c611b7789bd2019c41ecea1f047d96cfee17131e905ac120a819ddf0f88b6c8
900001 audit fields ['actual', 'actual-coverage', 'cost', 'disposition', 'issue', 'status'] terminal results {'after': 'COMPLETED', 'before': 'OPEN', 'result': 'updated'} {'after': '98236657', 'before': '4cc61d42', 'result': 'updated'}
900001 done delivered 14 ordered checks passed, CLOSED, Done, 6 provider writes verified, 0 pending, 1 commit afed32a22bf48bc588c7656f8cf11eb3f64cb11b
operation closeout-d2e9e0b714a5c9eda544ea1777dd67a73df84ff7c180ece8c82717f010b0ef6c audit 73be2ce6174a7e387bbbbd60dcde32284880c2399275fa2f34658d87cb4dccec
verified file remote afed32a22bf48bc588c7656f8cf11eb3f64cb11b
verified afed32a22bf48bc588c7656f8cf11eb3f64cb11b
{"parents":["85d27e75b21e2d9699ecb0638f89b1a813a40bdc","19986c1ed50bb8c3f3fe217f0654d2958fb6b8da"],"sha":"0376b73dff7517a4600ee826e8341c97a27f43d7","tree":"2a4999c8c80a99f10338516c53819d37dae30c92"}
Core Python	SUCCESS
aitm-ci	SUCCESS
collect-evidence	SUCCESS
Integration cap and #1045 coverage floor	SUCCESS
Build and archive the HTML coverage report	SKIPPED
Refresh GitHub Pages	SKIPPED
Core wheel / Core wheel qualification	SUCCESS
Core Linux containment	SUCCESS
Core tests (git-4)	SUCCESS
Core tests (git-3)	SUCCESS
Core tests (git-2)	SUCCESS
Core tests (git-1)	SUCCESS
Core tests (unit)	SUCCESS
Core wheel / Core installed wheel (linux)	SUCCESS
Publish verified Core release	SKIPPED
Measure core coverage	SUCCESS
Measure usage coverage	SUCCESS
Core wheel / Core wheel artifact	SUCCESS
agent-cost	SUCCESS
viewer	SUCCESS
python-base	SUCCESS
file-checks	SUCCESS
Measure tooling coverage	SUCCESS
Collect full test inventory (linux)	SUCCESS
Core release checker fixtures	SUCCESS
python	SUCCESS
quality	SUCCESS
history	SUCCESS
tia	SUCCESS
github-provider	SUCCESS
Core release candidate	SUCCESS
Core test plan	SUCCESS
Core released wheel (${{ matrix.host }})	SKIPPED
Core hosted published-wheel qualification	SKIPPED
Round 1 response from Codex
B1 disputed with evidence. The prior diff omitted unchanged lines. Full Traversal.seal below calls Terminal.finish before serializing the record. The installed reader found six changes including issue and status for both subjects. A regression assertion now tests the actual ordering in Core.
B2 fixed. Only batch signoff uses the invocation snapshot. Other sessions re-read native facts for authentication and observations. Test replaces the facts after initial resolve.
B3 fixed at the write boundary. Every batch send supplies before_write to the existing primary request. Immediately before client.request it checks mounting and matches the live local.resolve() identity. Reading a batch snapshot still uses the existing invocation anchor to avoid repeating costly Git work for every slot. No per-field permits. A changed policy blocks the send in a focused test. The previous elapsed numbers are for the original installation only. The final build verified prior saved commits without repeating timed writes.
        return GuardDecision("pass", "housekeeping-current")

    def seal(self, *, extra=()):
        i = self.intent
        if self.refresh and self.refresh() != Basis(i.scope, i.accepted):
            raise Hold("source evidence changed before commitment")
        if len(self.results) != len(i.calls):
            raise Hold("incomplete housekeeping traversal")
        if self.batch is not None:
            self._apply_batch()
        for result in self.results:
            for comparison in result.comparisons:
                if (
                    self.ports.housekeeping.observe(i.scope, comparison.target)
                    != comparison.prior
                ):
                    raise Hold(f"housekeeping drift: {comparison.target}")
        for comparison in extra:
            if (
                self.ports.housekeeping.observe(i.scope, comparison.target)
                != comparison.prior
            ):
                raise Hold("reversal drift")
        if self.terminal_required:
            finish = getattr(self.ports.housekeeping, "finish", None)
            if not callable(finish) or finish(i.scope, i.operation) is not True:
                raise Hold("guarded terminal closure unavailable")
            for result in self.results:
                for comparison in result.comparisons:
                    if (
                        self.ports.housekeeping.observe(i.scope, comparison.target)
                        != comparison.prior
                    ):
                        raise Hold(f"post-closure drift: {comparison.target}")
        record = dict(
            reversal=[asdict(d) for d in extra],
            slots=[(c.phase, c.identifier) for c in i.calls],
            operation=i.operation,
            scope=asdict(i.scope),
            results=[asdict(r) for r in self.results],
        )
        path = manifest_path(i.scope.story, i.operation)
        if self.batch is not None:
            record.update(
                changes=self.batch.audit,
                actor=i.journal.owner.actor.model_dump(mode="json"),
                at=datetime.now(UTC).isoformat(),
            )
            self.manifest = BlobWrite(path=path, content=encode(record))
            return digest(record)
        old = i.journal.read(path)
        if not old:
            i.journal.put(i.scope, path, record)
        elif old != encode(record):
            raise Hold("manifest changed, reconcile prior intent")
        return digest(record)


@dataclass(frozen=True)
class Request:
    installation: object
    profile: object
    life: object
        from aitm_core.signoff import _identity

        from .model import Observation

        if (
            authority.require() != view.binding
            or _identity(view, retro) != identity
            or (retro.story, retro.by.session) != (authority.story, authority.session)
        ):
            raise Hold("unbound signing request")
        s = route.intent.scope
        return Observation(
            ((authority.session, "approved", authority.story, s.cycle, s.revision),),
            identity,
        )

    route = start(
        replace(request, approval=approval), journal, ports, registry, recovery
    )
    if route and route.terminal_required and not recovery:
        route.batch = getattr(ports.housekeeping, "signoff_batch", None)
    return route


def stage(context, snapshot, life, raw, edge, *, outcome="open", preparing=False):
    from aitm_core.services import ServicePorts
    def request(self, account, method, path, body=None, *, gate=None, missing=False):
        try:
            require(re.fullmatch("[A-Za-z0-9-]+", account.name) is not None)
            if method != "GET" and gate is None:
                from .configured_board import _ITEM
                from .connection_reader import VIEW

                require(
                    method == "POST"
                    and path == "graphql"
                    and body["query"] in (_ITEM, VIEW)
                )
            token = (
                command(
                    [
                        checked(self.executable, self.checksum),
                        "auth",
                        "token",
                        "--hostname",
                        "github.com",
                        "--user",
                        account.name,
                    ],
                    env=CLEAN | {"GH_CONFIG_DIR": str(self.profile)},
                )
                .decode()
                .strip()
            )
            require(bool(token) and not any(c.isspace() for c in token))
            viewer = self._call(token, "GET", "user", None)
            require(
                type(viewer["id"]) is int
                and viewer["id"] == account.actor
                and viewer["login"] == account.name
            )
            return self._call(token, method, path, body, gate, missing)
        except Exception:
            raise Hold("account-bound GitHub exchange unavailable") from None


@dataclass(frozen=True)
class Terminal:
    requires_terminal = True
    scope: object
    operation: str
    host: object
    active: object

    def require(self, scope, operation):
        if (
            self.active() is not True
            or scope != self.scope
            or operation != self.operation
            or self.host.authorized(scope, operation) is not True
        ):
            raise Hold("missing current operator authorization")

    def observe(self, scope, target):
        self.require(scope, self.operation)
        return self.host.observe(scope, target)

    def drift_decisions(self, scope):
        self.require(scope, self.operation)
        return self.host.drift_decisions(scope)

    def require_pilot(self, scope):
        if type(self.host) is Close:
            self.require(scope, self.operation)
            return
        from .project24 import PROJECT

        if (
            scope.repo == "kburson/aitm"
            or scope.project == PROJECT
            or self.host.isolated_pilot(scope) is not True
        ):
            raise Hold("live cutover disabled")

    def pre_send(self, scope, delta):
        self.require(scope, self.operation)
        self.require_pilot(scope)
        return self.host.pre_send(scope, delta)

    def prepare_send(self, scope, delta):
        self.require(scope, self.operation)
        self.require_pilot(scope)
        send = self.host.prepare_send(scope, delta)
        if not callable(send):
            raise Hold("unsupported conditional operation")

        def guarded(key):
            self.require(scope, self.operation)
            self.require_pilot(scope)
            return send(key)

        return guarded

    def apply(self, scope, delta, key):
        self.prepare_send(scope, delta)(key)

    @property
    def signoff_batch(self):
        return self.host.batch if type(self.host) is Close else None

    def finish(self, scope, operation):
        self.require(scope, operation)
        if self.signoff_batch is not None:
            if self.signoff_batch.status != self.host.terminal:
                self.host._ready()
            return self.signoff_batch.finish()

        def state():
            values = []
            for field in ("issue-closed", "board-terminal"):
                ob = self.observe(scope, Target(scope.repo, scope.story, field))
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
index fd0c5ea4e..d582caca7 100644
--- a/packages/aitm-core/tests/unit/test_housekeeping_routes.py
+++ b/packages/aitm-core/tests/unit/test_housekeeping_routes.py
@@ -535,3 +535,54 @@ def test_each_failed_guard_prevents_terminal_seal(index):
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
+
+    def finish(scope, operation):
+        t.batch.audit.update(issue={"after": "COMPLETED"}, status={"after": "Done"})
+        return True
+
+    b.finish = finish
+    t.terminal_required = True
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
+        assert set(record["changes"]) == {"actual", "issue", "status"}
+        assert record["actor"] and record["at"]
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
index 1d0c1956d..4fb900d91 100644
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
@@ -104,9 +107,9 @@ class Native:
         )
 
     def authenticate(self, receipt):
-        return (
-            self.read(self.request, receipt.field) == receipt
-            and self.facts()["accepted"] == self.accepted
+        return self.read(self.request, receipt.field) == receipt and (
+            self.session.close.batch is not None
+            or self.facts()["accepted"] == self.accepted
         )
 
     def observe(self, scope, target):
@@ -117,7 +120,8 @@ class Native:
         )
         if target.field == "signoff":
             return self.request.approval()
-        value = immutable(self.facts()["observed"][target.field])
+        facts = self.snapshot if self.session.close.batch is not None else self.facts()
+        value = immutable(facts["observed"][target.field])
         return Observation(value, digest([asdict(scope), target.field, value]))
 
     def drift_decisions(self, scope):
@@ -186,12 +190,36 @@ class Session:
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
+                def before_write():
+                    self.require_mounted()
+                    require(self.matches(*op.local.resolve()))
+
+                def send(method, path, body):
+                    self.require_mounted()
+                    op.local.primary.request(
+                        self.route.actor, method, path, body, gate=before_write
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
@@ -214,6 +242,9 @@ class Session:
 
     def authenticated(self):
         self.route.active()
+        # Batch reads share the invocation snapshot. Each send checks live policy.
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
index 047a11cb5..86b28a23f 100644
--- a/packages/aitm-github/tests/test_connection_session.py
+++ b/packages/aitm-github/tests/test_connection_session.py
@@ -10,6 +10,7 @@ from test_configured import terminal
 from aitm_github.adoption import authorized_session, runtime
 from aitm_github.configured_close import Close
 from aitm_github.connection_session import Session
+from aitm_github.signoff_batch import SignoffBatch
 
 
 def fixture(monkeypatch, mode="signoff"):
@@ -98,7 +99,17 @@ def test_signoff_and_unmounted_refusal(monkeypatch):
             native.resolve(request)
         request.slots = tuple(("onEnter", key) for key in CHECKS)
         assert native.resolve(request) == s
-        assert native.authenticate(native.read(request, "ledger"))
+        receipt = native.read(request, "ledger")
+        assert native.authenticate(receipt)
+        with monkeypatch.context() as patch:
+            patch.setattr(
+                native,
+                "facts",
+                lambda: dict(accepted={"ledger": [2]}, observed={"ledger": [2]}),
+            )
+            assert not native.authenticate(receipt)
+            target = NS(authority=s.repo, story=s.story, field="ledger")
+            assert native.observe(s, target).value == (2,)
         op.ready = False
         with pytest.raises(Hold):
             host.finish(s, "signoff")
@@ -136,3 +147,102 @@ def test_merge_lease_and_revision(monkeypatch):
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
+
+
+def test_batch_refuses_changed_policy_before_send(monkeypatch, tmp_path):
+    session, _, op = fixture(monkeypatch)
+    op.signoff = True
+    op.schedule.effects = ()
+    op.schedule.operation = op.route.operation
+    monkeypatch.setattr(
+        "aitm_github.connection_session.state_directory", lambda repo: tmp_path
+    )
+    mounted = Session(op, session.action)
+    with authorized_session(mounted):
+        assert mounted.close.batch is not None
+        assert mounted.authenticated()
+        op.local.resolve = lambda: (
+            session.anchor,
+            NS(**(vars(session.policy) | {"revision": "changed"})),
+        )
+
+        def request(*args, gate):
+            gate()
+            pytest.fail("sent after policy changed")
+
+        op.local.primary = NS(request=request)
+        with pytest.raises(Hold):
+            mounted.close.batch.send("POST", "graphql", {})
+        assert len(op.writes) == 2
Supporting final sources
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
        return self.read(self.request, receipt.field) == receipt and (
            self.session.close.batch is not None
            or self.facts()["accepted"] == self.accepted
        )

    def observe(self, scope, target):
        require(
            self.authorized(scope, self.session.route.operation)
            and target.authority == scope.repo
            and target.story == scope.story
        )
        if target.field == "signoff":
            return self.request.approval()
        facts = self.snapshot if self.session.close.batch is not None else self.facts()
        value = immutable(facts["observed"][target.field])
        return Observation(value, digest([asdict(scope), target.field, value]))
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

                def before_write():
                    self.require_mounted()
                    require(self.matches(*op.local.resolve()))

                def send(method, path, body):
                    self.require_mounted()
                    op.local.primary.request(
                        self.route.actor, method, path, body, gate=before_write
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
        # Batch reads share the invocation snapshot. Each send checks live policy.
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
Reassess B1-B3 using complete context, and independently review the exact revised diff. Keep response concise. Give dated verdict ACCEPT or REVISE for base 85d27e75b21e2d9699ecb0638f89b1a813a40bdc head 19986c1ed50bb8c3f3fe217f0654d2958fb6b8da tree 2a4999c8c80a99f10338516c53819d37dae30c92. Give blocking findings with IDs, locations and reproducible failures or explicitly none. Separate optional advice. Confirm END-1477. END-1477
