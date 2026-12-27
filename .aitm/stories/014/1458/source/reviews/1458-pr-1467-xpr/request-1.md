Formal direct XPR #1458 pr round 1. Grok 4.7 High independent reviewer. Codex author and responder. No tools, no delegation. Decide ACCEPT or REVISE naming exact SHA256 6bd702462ce829bab55330fce1cc98b8f6eaf4d0d7f188f1b8f256d719a0ab31. List actionable findings with IDs or none. Under 300 words.
Formal direct XPR. Review the exact PR head including admitted snapshot and evidence fixes. Owner authorized local cleanup following the disconnected hold. No live authority. No unrelated requirements. Include F1 etc. No live calls or raw responses.
TARGET START
kburson/aitm PR #1467 base ab544314fc64b34ef1e2d3a7eaafbf601a61215a head c62a2c2470e5466dfe04340d83eb430b9bd765b9 tree 358b45bda0a1965f6056e4e92f06266db5a194f7
diff --git a/packages/aitm-core/src/aitm_core/migration/apply.py b/packages/aitm-core/src/aitm_core/migration/apply.py
index 06a7a8ea6cb21aedaa3b3cb86eece7cd942fe713..4a598bbfc2ddc1e113fe9ab8d39c313269a5d709 100644
--- a/packages/aitm-core/src/aitm_core/migration/apply.py
+++ b/packages/aitm-core/src/aitm_core/migration/apply.py
@@ -22,6 +22,7 @@ from aitm_core.description import description_path
 from aitm_core.documents import _parse, canonicalize
 from aitm_core.events import core_reducers, fold
 from aitm_core.machine.profile import WorkflowProfile, load_profile
+from aitm_core.migration import evidence as imported
 from aitm_core.migration.bindings import preserve_accepted_bindings
 from aitm_core.migration.inventory import inventory_v0
 from aitm_core.migration.prepare import (
@@ -276,6 +277,7 @@ def _story_files(
     opaque: tuple[MappedLegacyEvent, ...],
     aliases: tuple[MappedLegacyIssuanceAlias, ...],
     retained_paths: tuple[str, ...],
+    credit: imported.Evidence | None = None,
 ) -> dict[str, bytes]:
     if not isinstance(story.kind, ResolvedKind):
         raise ValueError("An unresolved required legacy kind blocks cutover.")
@@ -326,7 +328,13 @@ def _story_files(
     ) -> None:
         nonlocal sequence
         sequence += 1
-        if evidence is None:
+        if event_type == "core.doc.accepted":
+            actor = _IMPORTER
+            part_path, part_digest = (
+                imported.PATH,
+                _digest(context.inputs[imported.PATH]),
+            )
+        elif evidence is None:
             actor = _IMPORTER
             part_path, part_digest = header.path, header.raw_digest
         else:
@@ -401,6 +409,11 @@ def _story_files(
                 # An historical impediment is not a new workflow phase. Retain the raw event.
                 continue
             target = _state(raw_state, context.profile)
+            delivery = credit.delivery if credit and row is events[-1] else None
+            if delivery and (not target.terminal or previous.terminal):
+                raise ValueError(
+                    "delivery needs a final transition to the configured terminal"
+                )
             if target == previous:
                 continue
             if previous.terminal and target.terminal:
@@ -429,8 +442,10 @@ def _story_files(
                             }
                         ),
                         "mode": "advisory",
-                        "reason": "Imported legacy observation",
-                        "disposition": "unverified" if target.terminal else None,
+                        "reason": delivery or "Imported legacy observation",
+                        "disposition": ("delivered" if delivery else "unverified")
+                        if target.terminal
+                        else None,
                     }
                 ),
                 row,
@@ -457,6 +472,10 @@ def _story_files(
             active_kind = story.current_kind
             active_estimates.clear()
         elif row.event_type == "core.estimate.set":
+            if credit and credit.estimate:
+                append("core.estimate.set", credit.estimate, row)
+                active_estimates.add(credit.estimate.phase)
+                continue
             try:
                 estimate = Estimate.model_validate(
                     {
@@ -471,6 +490,12 @@ def _story_files(
             append("core.estimate.set", estimate, row)
             active_estimates.add(estimate.phase)
 
+    if credit and credit.documents:
+        if previous.terminal:
+            raise ValueError("cannot import planning acceptance for a terminal story")
+        for fact, _ in credit.documents:
+            retained_paths += (fact.path,)
+            append("core.doc.accepted", fact, None, timestamp=context.evidence_cutoff)
     replay = fold(bytes(stream).splitlines(keepends=True), core_reducers())
     folder = f".aitm/stories/{story.story // 100:03d}/{story.story}/"
     files = {
@@ -500,6 +525,8 @@ def _story_files(
             legacy_prose=(title, prose),
         )
     )
+    if credit:
+        files.update((fact.path, raw) for fact, raw in credit.documents)
     return files
 
 
@@ -548,7 +575,12 @@ def build_cutover(
     from aitm_core.migration.history import PATH, PREFIX, historical_overlay
     from aitm_core.relationships import validate_graph
 
+    credits = imported.reconcile(
+        declaration, build_context.inputs, headers, events, blocked_by
+    )
     deviations = set()
+    if credits:
+        deviations.add(imported.PREFIX + _digest(build_context.inputs[imported.PATH]))
     historical = None
     terminals = {}
     if any(d.startswith(PREFIX) for d in declaration.deviations):
@@ -653,6 +685,7 @@ def build_cutover(
                 declaration.migration_id,
                 opaque=tuple(opaque[story.story]),
                 aliases=tuple(aliases[story.story]),
+                credit=credits.get(story.story),
                 retained_paths=tuple(
                     retained[f".aitm/stories/{story.story // 100:03d}/{story.story}/"]
                 ),
diff --git a/packages/aitm-core/src/aitm_core/migration/bindings.py b/packages/aitm-core/src/aitm_core/migration/bindings.py
index aa94e94bc26e6c81a6a30e4ea202d487aa5abc71..9939c7bafaa951b5638c60434b53bd0cd39ff8d0 100644
--- a/packages/aitm-core/src/aitm_core/migration/bindings.py
+++ b/packages/aitm-core/src/aitm_core/migration/bindings.py
@@ -31,6 +31,7 @@ from aitm_core.reviews.patches import validate_patch
 from aitm_core.reviews.portable import (
     PortableManifest,
     PortableResponse,
+    ReconstructedRound,
     ReviewError,
     _parse_record,
 )
@@ -269,7 +270,10 @@ def _verify_digest(raw: bytes, expected: str) -> None:
 
 
 def _portable_bytes(
-    manifest: PortableManifest, originals: Mapping[str, bytes]
+    manifest: PortableManifest,
+    originals: Mapping[str, bytes],
+    *,
+    turns: list[ReconstructedRound] | None = None,
 ) -> tuple[bytes, str]:
     if sum(name.startswith("patch-") for name in originals) != manifest.rounds + 1:
         raise ReviewError(
@@ -287,6 +291,7 @@ def _portable_bytes(
         patch = f"patch-{index:03d}.diff"
         before = current
         current = _replay(current, artifact, originals[patch], create=False)
+        responses = []
         for role, raw in (("reviewer", before), ("author", current)):
             name = f"{role}-response-{index}.md"
             if name not in originals:
@@ -312,6 +317,11 @@ def _portable_bytes(
             ):
                 raise ValueError("portable review turn conflicts with the manifest")
             _verify_digest(raw, turn.artifact_digest)
+            responses.append(turn)
+        if turns is not None:
+            if len(responses) != 2:
+                raise ReviewError("missing review response")
+            turns.append(ReconstructedRound(*responses, before, current))
     _verify_digest(current, manifest.final_digest)
     return current, coverage
 
diff --git a/packages/aitm-core/src/aitm_core/migration/evidence.py b/packages/aitm-core/src/aitm_core/migration/evidence.py
new file mode 100644
index 0000000000000000000000000000000000000000..bf6fad10cbf654412380096be8a161dc3daf4cab
--- /dev/null
+++ b/packages/aitm-core/src/aitm_core/migration/evidence.py
@@ -0,0 +1,262 @@
+"""Carry declared legacy evidence into a new cutover without changing old receipts."""
+
+from dataclasses import dataclass
+from hashlib import sha256
+from typing import Literal
+
+import rfc8785
+from pydantic import Field
+
+from aitm_core.documents import canonicalize
+from aitm_core.migration.bindings import _portable_bytes
+from aitm_core.models.documents import DocumentSchema
+from aitm_core.models.lifecycle import (
+    Digest,
+    DocumentAcceptance,
+    Estimate,
+    LifecycleFact,
+    Positive,
+    RepositoryPath,
+    Text,
+)
+from aitm_core.reviews.policy import ReviewPolicy, validate_review
+from aitm_core.reviews.portable import (
+    Original,
+    PortableManifest,
+    ReconstructedReview,
+    _parse_record,
+)
+from aitm_core.reviews.topology import IdentityBinding, IdentityMapping, Participant
+
+PATH = ".aitm/migration-evidence.json"
+PREFIX = "evidence-"
+
+
+class Review(LifecycleFact):
+    bundle: RepositoryPath
+    artifact: RepositoryPath
+    raw: Digest
+    namespace: Text
+    author: tuple[Text, Text]
+    reviewer: tuple[Text, Text]
+
+
+class Document(Review):
+    canonical: Digest
+
+
+class Record(LifecycleFact):
+    story: Positive
+    issue: Text
+    header: Digest
+    events: Digest
+
+
+class Planning(Record):
+    generation: Literal[1]
+    design: Document
+    plan: Document
+
+
+class Delivery(Record):
+    closed: Literal[True]
+    disposition: Literal["delivered"]
+    observation: Digest
+    result: Review
+
+
+class Selection(LifecycleFact):
+    schema_version: Literal["aitm.migration-evidence/v1"] = Field(alias="schema")
+    planning: Planning
+    deliveries: tuple[Delivery, ...]
+
+
+@dataclass(frozen=True)
+class Evidence:
+    delivery: str | None = None
+    estimate: Estimate | None = None
+    documents: tuple[tuple[DocumentAcceptance, bytes], ...] = ()
+
+
+def _hash(raw):
+    return sha256(raw).hexdigest()
+
+
+def _review(ref, story, folder, files, policy):
+    if not ref.bundle.startswith(folder) or not ref.artifact.startswith(folder):
+        raise ValueError("review outside selected story and role")
+    prefix = ref.bundle + "/"
+    originals = {k[len(prefix) :]: v for k, v in files.items() if k.startswith(prefix)}
+    name = "review-manifest.md"
+    manifest = _parse_record(originals[name], PortableManifest, name)
+    if (manifest.story, manifest.level, manifest.artifact_path) != (
+        story,
+        "xpr",
+        ref.artifact,
+    ):
+        raise ValueError("review does not name selected artifact")
+    turns = []
+    raw, coverage = _portable_bytes(manifest, originals, turns=turns)
+    if (
+        coverage != "portable-turns-verified"
+        or raw != files[ref.artifact]
+        or _hash(raw) != ref.raw
+    ):
+        raise ValueError("incomplete or stale reviewed evidence")
+    record = ReconstructedReview(
+        manifest,
+        turns[0].input_bytes,
+        raw,
+        tuple(turns),
+        tuple(Original(k, v) for k, v in originals.items()),
+    )
+    identities = IdentityMapping(
+        PATH,
+        tuple(
+            IdentityBinding(Participant(ref.namespace, s, p), s, p)
+            for s, p in (ref.author, ref.reviewer)
+        ),
+    )
+    validate_review(record, ReviewPolicy(("declared-manual",), identities))
+    if "declared-manual" not in policy.assurances:
+        raise ValueError("review assurance not permitted")
+    return raw
+
+
+def _document(record, role, folder, declaration, files, policy):
+    ref = getattr(record, role)
+    if getattr(policy, role) != ("xpr",):
+        raise ValueError("unsupported document review requirements")
+    raw = _review(ref, record.story, folder + role + "/", files, policy)
+    path = folder + role + "/migrated.md"
+    if path in files or raw.startswith(b"---") or not raw.strip():
+        raise ValueError("expected plain Markdown and a free migration path")
+    metadata = rfc8785.dumps(dict(schema="aitm.doc/v1", story=record.story, role=role))
+    native = b"---\n" + metadata + b"\n---\n" + raw
+    identity = canonicalize(native, DocumentSchema())
+    if identity.canonical_sha256 != ref.canonical:
+        raise ValueError("migration document differs from reconciled content")
+    return DocumentAcceptance(
+        role=role,
+        path=path,
+        canonical_version="aitm.authored-content/v1",
+        canonical_digest=ref.canonical,
+        raw_digest=identity.raw_sha256,
+        review_refs=(
+            ref.bundle + "/review-manifest.md",
+            "original-body:sha256:" + ref.raw,
+        ),
+        levels=("xpr",),
+        policy_digest=declaration.declaration_hash,
+        source_planning_sha=declaration.expected_tip,
+        plan_generation=record.generation,
+    ), native
+
+
+def _match(record, files, header, rows):
+    folder = f".aitm/stories/{record.story // 100:03d}/{record.story}/"
+    if (
+        header.path != folder + "story.md"
+        or header.raw_digest != record.header
+        or header.fields.get("id") != record.story
+        or header.fields.get("issue") != record.issue
+        or _hash(files[folder + "events.jsonl"]) != record.events
+        or any(
+            r.event_type
+            not in {
+                "core.story.graduated",
+                "core.state.entered",
+                "core.estimate.set",
+                "core.rank.set",
+                "core.link.dependency-reconciled",
+            }
+            for r in rows
+        )
+        or not rows
+        or rows[0].event_type != "core.story.graduated"
+        or rows[0].data.get("issue") != record.issue
+        or rows[-1].event_type != "core.state.entered"
+        or rows[-1].data.get("state") != header.fields.get("state")
+    ):
+        raise ValueError("selected legacy identity or state disagrees with inventory")
+    return folder
+
+
+def reconcile(declaration, files, headers, events, blocked_by):
+    """Only the committed deviation selects credit. A planning file alone cannot."""
+    pins = [v for v in declaration.deviations if v.startswith(PREFIX)]
+    if not pins:
+        return {}
+    raw = files.get(PATH)
+    if not raw or pins != [PREFIX + _hash(raw)]:
+        raise ValueError("missing or stale migration evidence index")
+    selection = Selection.model_validate_json(raw)
+    if rfc8785.dumps(selection.model_dump(mode="json", by_alias=True)) != raw:
+        raise ValueError("expected canonical migration evidence")
+    target = selection.planning
+    n = target.story
+    ids = [row.story for row in selection.deliveries]
+    if (
+        n in ids
+        or len(set(ids)) != len(ids)
+        or sorted(ids) != sorted(blocked_by.get(n, ()))
+    ):
+        raise ValueError("delivery selection must match the current prerequisites")
+    policy = declaration.configuration.review.documents
+    try:
+        header = headers[n]
+        rows = events[n]
+        folder = _match(target, files, header, rows)
+        estimates = [r.data for r in rows if r.event_type == "core.estimate.set"]
+        if (
+            len(estimates) != 1
+            or estimates[0] != header.fields.get("estimate")
+            or set(estimates[0]) != {"agent-hours", "size"}
+        ):
+            raise ValueError("legacy refinement disagrees with header")
+        estimate = Estimate(
+            phase="refine",
+            basis="effort",
+            agent_hours=estimates[0]["agent-hours"],
+            size=estimates[0]["size"],
+            priority=header.fields["priority"],
+        )
+        if estimate.agent_hours <= 0 or not estimate.size.strip():
+            raise ValueError("incomplete legacy refinement")
+        result = {
+            n: Evidence(
+                estimate=estimate,
+                documents=tuple(
+                    _document(target, role, folder, declaration, files, policy)
+                    for role in ("design", "plan")
+                ),
+            )
+        }
+        for row in selection.deliveries:
+            number = row.story
+            history = events[number]
+            folder = _match(row, files, headers[number], history)
+            provenance = history[-1].provenance
+            if (
+                not isinstance(provenance, dict)
+                or provenance.get("route") != "manual-bootstrap"
+                or provenance.get("runtime_transition") is not False
+            ):
+                raise ValueError("unsupported terminal provenance")
+            observation = dict(
+                story=number,
+                issue=row.issue,
+                closed=row.closed,
+                disposition=row.disposition,
+                events=row.events,
+                artifact=row.result.raw,
+            )
+            if row.observation != _hash(rfc8785.dumps(observation)):
+                raise ValueError("delivery observation disagrees with selected record")
+            _review(row.result, number, folder + "plan/", files, policy)
+            result[number] = Evidence(
+                delivery=f"Imported historical delivery from {row.result.bundle}, observation sha256:{row.observation}"
+            )
+        return result
+    except KeyError as exc:
+        raise ValueError("missing selected migration evidence") from exc
diff --git a/packages/aitm-core/src/aitm_core/store/fetch.py b/packages/aitm-core/src/aitm_core/store/fetch.py
index e65b5aab3856144dddffc34abc110e12e61806f0..687973e07a50c49097fb69e043b5f4a351bc020c 100644
--- a/packages/aitm-core/src/aitm_core/store/fetch.py
+++ b/packages/aitm-core/src/aitm_core/store/fetch.py
@@ -37,7 +37,7 @@ from aitm_core.store.state_filesystem import STATE_FILESYSTEM
 from aitm_core.store.validation import (
     ForwardRepairVerifier,
     ValidationReport,
-    validate_history,
+    _validate_history,
 )
 
 
@@ -458,18 +458,13 @@ class _ContinuityStore:
             return ValidationReport(
                 LocalOutcome.UNAVAILABLE, tip, "admitted code pin could not be verified"
             )
-        anchor = self.store.model_copy(update={"code_default_ref": pin})
-        verifier = self.policy.forward_repair_verifier
-
-        def verify(_pinned_anchor, diagnosis, candidate):
-            assert verifier is not None
-            return verifier(self.store, diagnosis, candidate)
-
-        return validate_history(
-            anchor,
+        # The pin fixes the revision. Historical approvals name the configured branch.
+        return _validate_history(
+            self.store,
             tip,
-            repository=self.repository,
-            forward_repair_verifier=verify if verifier is not None else None,
+            self.repository,
+            self.policy.forward_repair_verifier,
+            admitted_code=code,
         )
 
     def append(self, entry: _JournalEntry) -> str:
diff --git a/packages/aitm-core/src/aitm_core/store/validation.py b/packages/aitm-core/src/aitm_core/store/validation.py
index 916c34b0708984a024fd1fa333524f0b90c01d93..b73e95773b309cd18ce7b2abddb02642ff3e5b40 100644
--- a/packages/aitm-core/src/aitm_core/store/validation.py
+++ b/packages/aitm-core/src/aitm_core/store/validation.py
@@ -465,6 +465,7 @@ def _walk(
     repository: Repository,
     forward_repair_verifier: ForwardRepairVerifier | None,
     *,
+    admitted_code: str | None = None,
     accept_prefix: Callable[[_NativePrefix], None] | None = None,
     prefix: _NativePrefix | None = None,
     candidate: Snapshot | None = None,
@@ -481,7 +482,11 @@ def _walk(
             LocalOutcome.UNAVAILABLE, revision, "complete-planning-history-required"
         )
     anchor_root = repository._oid(anchor.root_commit)
-    code = repository.resolve_commit_ref(anchor.code_default_ref)
+    code = (
+        repository.resolve_commit_ref(anchor.code_default_ref)
+        if admitted_code is None
+        else repository._oid(admitted_code)
+    )
     if repository.has_common_ancestor(revision, code):
         return ValidationReport(LocalOutcome.INTEGRITY_ERROR, revision, "code-ancestry")
 
@@ -761,6 +766,7 @@ def _validate_history(
     repository: Repository,
     verifier: ForwardRepairVerifier | Literal["default"] | None,
     *,
+    admitted_code: str | None = None,
     accept_prefix: Callable[[_NativePrefix], None] | None = None,
     prefix: _NativePrefix | None = None,
     candidate: Snapshot | None = None,
@@ -775,6 +781,7 @@ def _validate_history(
             tip,
             repository,
             verifier,
+            admitted_code=admitted_code,
             accept_prefix=accept_prefix,
             prefix=prefix,
             candidate=candidate,
diff --git a/packages/aitm-core/tests/unit/test_migration_evidence.py b/packages/aitm-core/tests/unit/test_migration_evidence.py
new file mode 100644
index 0000000000000000000000000000000000000000..c00dbabc95ab42f644adf2980447b4ee5365b79a
--- /dev/null
+++ b/packages/aitm-core/tests/unit/test_migration_evidence.py
@@ -0,0 +1,330 @@
+"""Reconcile explicitly selected v0 facts using only in-memory observations."""
+
+import json
+from hashlib import sha256
+from types import SimpleNamespace as NS
+
+import pytest
+import rfc8785
+
+from aitm_core.documents import canonicalize
+from aitm_core.migration.evidence import PATH, reconcile
+from aitm_core.models.documents import DocumentSchema
+
+
+def digest(raw):
+    return sha256(raw).hexdigest()
+
+
+def review(files, number, role):
+    folder = f".aitm/stories/000/{number}/{role}"
+    path = f"{folder}/original.md"
+    bundle = folder + "/portable"
+    raw = b"# Reviewed\n"
+    files[path] = raw
+    identity = dict(story=number, artifact_path=path, level="xpr")
+    h = "sha256:" + digest(raw)
+
+    def write(name, fields, body=""):
+        files[bundle + "/" + name] = (
+            b"---\n"
+            + json.dumps(identity | fields).encode()
+            + b"\n---\n"
+            + body.encode()
+        )
+
+    write(
+        "review-manifest.md",
+        dict(
+            schema="aitm.review-manifest/v0",
+            authority_assurance="declared-manual",
+            session_identity_kind="test",
+            rounds=1,
+            outcome="exhausted",
+            base_digest=h,
+            final_digest=h,
+        ),
+    )
+    files[bundle + "/patch-000.diff"] = (
+        f"diff --git a/{path} b/{path}\nnew file mode 100644\n--- /dev/null\n+++ b/{path}\n@@ -0,0 +1 @@\n+# Reviewed\n"
+    ).encode()
+    files[bundle + "/patch-001.diff"] = b""
+    for who in ("author", "reviewer"):
+        write(
+            who + "-response-1.md",
+            dict(
+                schema="aitm.review-response/v0",
+                role=who,
+                round=1,
+                artifact_digest=h,
+                agent=dict(host="cli", model_id="test", effort="high", provider=who),
+                **{who + "_session": who},
+                **({"patch": "patch-001.diff"} if who == "author" else {}),
+            ),
+            "## Decision\naccepted\n" if who == "reviewer" else "",
+        )
+    return dict(
+        bundle=bundle,
+        artifact=path,
+        raw=digest(raw),
+        namespace="test",
+        author=["author", "author"],
+        reviewer=["reviewer", "reviewer"],
+    )
+
+
+@pytest.fixture
+def sample():
+    files, headers, events = {}, {}, {}
+
+    def row(n, state):
+        folder = f".aitm/stories/000/{n}/"
+        issue = f"fixture#{n}"
+        files[folder + "events.jsonl"] = b"events"
+        headers[n] = NS(
+            path=folder + "story.md",
+            raw_digest="a" * 64,
+            fields=dict(id=n, state=state, issue=issue),
+        )
+        events[n] = [
+            NS(event_type="core.story.graduated", data=dict(issue=issue)),
+            NS(
+                event_type="core.state.entered",
+                data=dict(state=state),
+                provenance=dict(route="manual-bootstrap", runtime_transition=False),
+            ),
+        ]
+        return dict(story=n, issue=issue, header="a" * 64, events=digest(b"events"))
+
+    target = row(10, "ready")
+    estimate = {"agent-hours": 2, "size": "S"}
+    headers[10].fields.update(priority="P2", estimate=estimate)
+    events[10].insert(1, NS(event_type="core.estimate.set", data=estimate.copy()))
+    for role in ("design", "plan"):
+        doc = review(files, 10, role)
+        raw = (
+            b'---\n{"schema":"aitm.doc/v1","story":10,"role":"'
+            + role.encode()
+            + b'"}\n---\n# Reviewed\n'
+        )
+        target[role] = doc | dict(
+            canonical=canonicalize(raw, DocumentSchema()).canonical_sha256
+        )
+    delivery = row(9, "closed") | dict(
+        result=review(files, 9, "plan"),
+        closed=True,
+        disposition="delivered",
+    )
+    delivery["observation"] = digest(
+        rfc8785.dumps(
+            dict(
+                story=9,
+                issue="fixture#9",
+                closed=True,
+                disposition="delivered",
+                events=delivery["events"],
+                artifact=delivery["result"]["raw"],
+            )
+        )
+    )
+    data = dict(
+        schema="aitm.migration-evidence/v1",
+        planning=target | dict(generation=1),
+        deliveries=[delivery],
+    )
+    policy = NS(design=("xpr",), plan=("xpr",), assurances=("declared-manual",))
+
+    def run(pin=None, assurances=("declared-manual",)):
+        policy.assurances = assurances
+        files[PATH] = rfc8785.dumps(data)
+        d = NS(
+            deviations=("evidence-" + digest(files[PATH]),) if pin is None else pin,
+            expected_tip="f" * 40,
+            declaration_hash="e" * 64,
+            configuration=NS(review=NS(documents=policy)),
+        )
+        return reconcile(d, files, headers, events, {10: [9]})
+
+    return run, data, files, events
+
+
+def test_exact_selection(sample):
+    run, data, files, events = sample
+    assert run(()) == {}
+    result = run()
+    assert set(result) == {9, 10}
+    assert result[9].delivery
+    assert result[10].estimate.priority == "P2"
+    assert [fact.role for fact, raw in result[10].documents] == ["design", "plan"]
+    for fact, raw in result[10].documents:
+        assert raw.endswith(b"# Reviewed\n") and digest(raw) == fact.raw_digest
+        assert fact.policy_digest == "e" * 64 and fact.source_planning_sha == "f" * 40
+    with pytest.raises(ValueError):
+        run(("evidence-" + "0" * 64,))
+
+
+@pytest.mark.parametrize(
+    "fault",
+    [
+        "observation",
+        "superseded",
+        "wrong-story",
+        "wrong-issue",
+        "missing",
+        "duplicate",
+        "log",
+        "estimate",
+        "terminal",
+        "foreign",
+        "changed",
+        "verdict",
+        "missing-turn",
+        "collision",
+        "canonical",
+        "identity",
+        "not-delivered",
+        "not-closed",
+        "generation",
+    ],
+)
+def test_requires_matching_evidence(sample, fault):
+    run, data, files, events = sample
+    p = data["planning"]
+    d = data["deliveries"][0]
+    doc = p["design"]
+    response = doc["bundle"] + "/reviewer-response-1.md"
+    match fault:
+        case "observation":
+            d["observation"] = "a" * 64
+        case "superseded":
+            events[10].insert(-1, NS(event_type="core.estimate.corrected", data={}))
+        case "wrong-story":
+            d["story"] = 99
+        case "wrong-issue":
+            d["issue"] = "other"
+        case "missing":
+            data["deliveries"] = []
+        case "duplicate":
+            data["deliveries"].append(d)
+        case "log":
+            p["events"] = "0" * 64
+        case "estimate":
+            events[10][1].data["size"] = "L"
+        case "terminal":
+            events[9][-1].data["state"] = "open"
+        case "foreign":
+            p["plan"] = d["result"] | dict(canonical=doc["canonical"])
+        case "changed":
+            files[doc["artifact"]] += b"changed"
+        case "verdict":
+            files[response] = files[response].replace(
+                b"accepted", b"revisions-requested"
+            )
+        case "missing-turn":
+            del files[response]
+        case "collision":
+            files[".aitm/stories/000/10/design/migrated.md"] = b"taken"
+        case "canonical":
+            doc["canonical"] = "0" * 64
+        case "identity":
+            doc["author"] = doc["reviewer"]
+        case "not-delivered":
+            d["disposition"] = "unverified"
+        case "not-closed":
+            d["closed"] = False
+        case "generation":
+            p["generation"] = 2
+    with pytest.raises(ValueError):
+        run()
+
+
+def test_policy_assurances_are_alternatives(sample):
+    run, *_ = sample
+    with pytest.raises(ValueError, match="assurance not permitted"):
+        run(assurances=("independently-attested",))
+    assert run(assurances=("declared-manual", "independently-attested")) == run()
+
+
+def test_cutover_story_projection(sample):
+    from aitm_core.documents import _parse
+    from aitm_core.events import core_reducers, fold
+    from aitm_core.migration.apply import SourceContext, _story_files
+    from aitm_core.migration.v0 import map_v0
+    from aitm_core.models.lifecycle import Relationships
+    from aitm_core.models.operations import story_event_path
+    from tests.unit.test_c46_mapping import (
+        TIMESTAMP,
+        header,
+        inventory,
+        record,
+        records,
+    )
+
+    run, _, files, events = sample
+    credits = run()
+    unselected = run(())
+    profile = NS(
+        id="example",
+        source=NS(digest="1" * 64),
+        lifecycle=NS(terminal="closed", non_delivery="closed"),
+        states=[NS(id=s, label=s) for s in ("ready", "closed")],
+    )
+    context = SourceContext(profile, files, TIMESTAMP, {}, {})
+
+    def project(n, selected):
+        path = story_event_path(n)
+        rows = [
+            record(n, e.event_type, e.data, provenance=getattr(e, "provenance", {}))
+            for e in events[n]
+        ]
+        if n == 9:
+            rows.insert(1, record(n, "core.state.entered", dict(state="ready")))
+        source = {
+            path: records(*rows),
+            path.replace("events.jsonl", "story.md"): header(n, "story"),
+        }
+        files.update(source)
+        i = inventory(source)
+        m = map_v0(i)
+        out = _story_files(
+            i.headers[0],
+            m.stories[0],
+            m.events,
+            Relationships(),
+            context,
+            "fixture",
+            opaque=(),
+            aliases=(),
+            retained_paths=(),
+            credit=selected.get(n),
+        )
+        life = fold(out[path].splitlines(keepends=True), core_reducers()).domains[
+            "lifecycle"
+        ]
+        return life, out
+
+    original, plain = project(9, unselected)
+    assert original.transitions[-1].disposition == "unverified"
+    assert project(9, {})[1] == plain
+    delivered, _ = project(9, credits)
+    assert len(delivered.transitions) == len(original.transitions)
+    assert delivered.transitions[-1].mode == "advisory"
+    assert delivered.transitions[-1].disposition == "delivered"
+    assert not project(10, unselected)[0].accepted_documents
+    life, out = project(10, credits)
+    assert life.estimates["refine"] == credits[10].estimate
+    assert set(life.accepted_documents) == {"design", "plan"}
+    for role, fact in life.accepted_documents.items():
+        assert fact.path not in files
+        assert digest(out[fact.path]) == fact.raw_digest
+        assert (
+            canonicalize(out[fact.path], DocumentSchema()).canonical_sha256
+            == fact.canonical_digest
+        )
+        assert (
+            role + "/migrated.md"
+            in _parse(out[".aitm/stories/000/10/story.md"]).header["files"]
+        )
+    profile.lifecycle.terminal = "other"
+    with pytest.raises(ValueError, match="final transition to the configured terminal"):
+        project(9, credits)
diff --git a/packages/aitm-core/tests/unit/test_migration_validation.py b/packages/aitm-core/tests/unit/test_migration_validation.py
index e5acf90aa82592c3856ff49f9ae2c84cd5987f89..0de581636edf995f99fab684291d50da68081f43 100644
--- a/packages/aitm-core/tests/unit/test_migration_validation.py
+++ b/packages/aitm-core/tests/unit/test_migration_validation.py
@@ -1,12 +1,14 @@
 """Check fresh adoption histories and migration ref conditions with isolated ports."""
 
 import json
+from types import SimpleNamespace
 
 import pytest
 
 from aitm_core.migration import apply as builder
 from aitm_core.models.common import LocalOutcome
 from aitm_core.models.config import LegacyRoot
+from aitm_core.store.fetch import RefreshPolicy, _code_pin, _ContinuityStore
 from aitm_core.store.objects import GitCommandError, Repository
 from aitm_core.store.refs import GitRefAdapter, RefIdentity, RefUpdate
 from aitm_core.store.validation import classify_planning_path, validate_history
@@ -35,6 +37,7 @@ def adoption(store, git_facts, monkeypatch):
         adapter_version="v0",
         allowed_deviations=("legacy-root-readme",),
     )
+    admitted = facts.refs[CODE.name]
     receipt = json.dumps(
         {
             "schema": "aitm.migration-receipt/v1",
@@ -45,7 +48,7 @@ def adoption(store, git_facts, monkeypatch):
             "deviations": ["legacy-root-readme"],
             "input_hashes": {"README.md": "b" * 64},
             "payload_tree_hash": "c" * 64,
-            "code_revision": facts.refs[CODE.name],
+            "code_revision": admitted,
             "workflow_digest": "d" * 64,
             "migration_id": "adoption-fixture",
         }
@@ -58,7 +61,7 @@ def adoption(store, git_facts, monkeypatch):
     def committed(selected_repo, selected_anchor, selected_code):
         assert selected_repo is repo
         assert selected_anchor == anchor
-        assert selected_code == facts.refs[CODE.name]
+        assert selected_code == admitted
         return commitment
 
     def validate(
@@ -74,6 +77,27 @@ def adoption(store, git_facts, monkeypatch):
     return repo, anchor, facts, root, approved, cutover
 
 
+def test_refresh_keeps_branch_identity_and_the_admitted_revision(adoption):
+    repo, anchor, facts, _, _, cutover = adoption
+    installation = SimpleNamespace(
+        repository=repo, store=anchor, planning_repository="fixture"
+    )
+    continuity = _ContinuityStore(RefreshPolicy(installation))
+    admitted = facts.refs[CODE.name]
+    pin = _code_pin(repo, admitted)
+    advanced = facts.seed(facts.commits[admitted], {"code.txt": b"later"}, "Advance")
+    facts.refs[CODE.name] = advanced.revision
+
+    def validate():
+        return continuity.validate(cutover.revision, admitted).outcome
+
+    assert validate() == LocalOutcome.UNAVAILABLE
+    facts.refs[pin] = advanced.revision
+    assert validate() == LocalOutcome.UNAVAILABLE
+    facts.refs[pin] = admitted
+    assert validate() == LocalOutcome.COMPLETED
+
+
 def test_verified_cutover_is_followed_by_ordinary_v1_history(adoption):
     repo, anchor, facts, _, _, cutover = adoption
     following = facts.seed(cutover, {README: b"Current planning docs"}, "Normal edit")
TARGET END
Independent formal PR-head XPR of both fixes. Evaluate the entire exact diff for regressions, security, correctness and coverage. Explicitly name the head SHA and target digest in the verdict. Only the following design and validation context is supplemental.
# #1458 · Keep the selected branch separate from the commit being checked

Users choose a code branch once. An internal name for its snapshot should never require another permission decision. During installed refresh, history validation substitutes a private Git ref for the configured branch. A historical migration approval then rejects the correct snapshot.

Keep the original store anchor throughout refresh. Pass the exact admitted code commit separately to private history validation after the existing direct pin check. Use that immutable commit for the history walk, including ancestry and migration verification, without resolving the moving branch again. Use the configured branch for approval identity. Keep other callers and public interfaces unchanged. No new controls, settings or approval steps. No special repository names, alias matching, relaxed witness comparisons, or changes to delivery credit or workflow rules.

Success means the original retained migration passes this check in a fresh disconnected installation, including after the selected branch advances independently of the checked snapshot. Missing or incorrect pins and unrelated configured branches must still fail. No production action or closeout is implied.
# #1458 · Carry forward verified planning and delivery records

The user needs existing evidence recognized during v0 migration. AITM is an installable, configurable toolkit. No owner-specific names, special story numbers, hosted calls, signatures, workflow edits or extra approval ceremony belong in this change.

Use the existing exact migration declaration to opt into a small, digest-bound evidence index from the pinned planning tree. The migration operator reconciles the supporting facts before including them. This is an explicit assertion of historical decisions, not an independent live observation. A file alone has no authority. An absent opt-in leaves every previous migration unchanged. Reject stale, contradictory or missing selected evidence. Do not infer credit from titles, prose, status alone or unrelated completions.

For a selected open story, validate the legacy refinement event against the current header hours, size and priority. Import the original effort estimate. Check accepted design and plan against their exact portable XPR records and applicable document policy. Keep raw originals and review records. Generate separate native documents adding only mandatory schema, story and role metadata to the unchanged reviewed body. Record the distinction and link to the original review without claiming the new bytes were reviewed. Bind acceptance to the migration policy and input commit. Do not invent implementation source, pickup or JIT evidence.

For selected prerequisites only, require matching terminal history, a reviewed completion artifact and explicit reconciled closed and Delivered evidence bound to the issue, event and current inventory. Import only that terminal disposition as historical delivery. Preserve advisory provenance. Never create a native runtime transition, merge proof or signoff. No changes to guards, dependencies or the authority of unrelated records.

Prove this using synthetic declarations on copies of retained Q-06 data, adding the exact previously accepted local planning files to a new isolated input commit. The earlier immutable snapshot remains intact. Require installed readback of both document acceptances, refinement and dependency delivery and an unobstructed Plan admission guard. This grants no transition or closeout. No live actions.

## Exact lifecycle readback

Use the existing migration-generated core.state.changed backfill for the recorded terminal transition. The lifecycle reducer folds this into transitions[-1].disposition. Require delivered on both selected prerequisites, retaining the original manual-bootstrap evidence and advisory mode. No new transition is performed.

The reconciled index selects the original raw SHA-256, portable review path and expected native canonical digest for each planning document, and its reconciled generation (one for the first native pair). The approved declaration commits to the index hash and exact input tip. The projected core.doc.accepted facts bind those inputs to source_planning_sha and policy_digest from that declaration. Those two values are derived at cutover to avoid a self-referential hash. The review levels refer to the original body only. Read back both native documents and compare the original body, native raw and canonical hashes, source review references, generation, policy and tip. Require #1458's actual reconciled refine estimate of P1, M, 3 agent-hours, basis effort, plus both delivery dispositions and all Plan admission guard results. These sample values never enter product defaults. No opt-in preserves old output. Invalid selected evidence stops before publication.
# #1458 · Disconnected migration readback

Scope is recognition of prior decisions. Before this fix the migration left the selected story without native planning credit and its prerequisites without delivered dispositions. No policy, guard or workflow was changed. The local candidate builds on 4cb105f5d9a903476301aa6ace58fbb9a029f8fb. All Git effects below belong to disposable file-only fixtures under network denial. Direct XPR ran separately.

## Inputs and run

Retained Q-06 observations agreed across 855 normalized rows. #1456 and #1457 were closed, Done and Delivered. #1458 was open and Ready for Plan. Verified four original accepted documents and portable review histories. The retained planning tip c881f2992d4c34a2da3c225aefe30f9e32f967b7 lacked some local evidence. Added the two original #1458 documents, their review material and the explicit migration index in fixture commit 3679041b8f0d7889de07cd2c94add11685b3810c. This opt-in requires prior reconciliation by the operator. Core checks the bound historical claim and its supporting records. It cannot independently verify the current hosted disposition.

Fixture trunk ab544314fc64b34ef1e2d3a7eaafbf601a61215a plus synthetic historical witness 6d3d54c3fb209c9846d048e790e31a32c20eef87 and local declaration d85ad4c099bf933404446a3f532345612e4674a0. Installed Core wheel SHA256 7005c67ea0fc35929e46aba4ff4444627eb327f60316ae8cd51f0caec522cc7a and unchanged GitHub adapter d062a0e37e0efb9261344b64bc538d9c42b23cc8be6352cc9e0744f4a2d1b1e7. Compared all 292 and 35 installed modules to source. Two identical predictions, then one simulated apply on December 27 2026 from 15:48:28 to 15:58:00 UTC. A clone destination collided with the observer script before the independent read. Renamed the script and used a fresh clone. No repeat apply.

## Checks

One planning successor a64a117797a9892d97e3baba77608224a3f803c4. Verified all 17,084 predicted files plus receipt and preservation of all 13,247 inputs including 3,379 archived originals. Verified 837 mappings, 9,977 regular and 3 opaque occurrences, 1,458 dependency links and 767 parent links. Across 835 runtime logs only #1456 and #1457 received historical advisory delivery credit. Only #1458 received accepted design and plan. Checked original bodies, native hashes, review references, policy, input commit, generation, refinement (P1, M, 3 agent-hours) and dependencies. Direct design acceptance, refinement and dependency guards passed.

Fresh observer init verified local installation and left host and provider setup pending offline. The installed explain command with refresh verified the same shared tip and returned completed for the Ready for Plan to Plan preview. Both configured admission slots passed. Binding, generation and session remain ordinary execution inputs. There was no promotion, activation, live migration or issue closure. A live run would need the evidence staged in its own planning input and an updated declaration. Fixture commits and observations confer no live authority.

Local commit c62a2c2470e5466dfe04340d83eb430b9bd765b9 matches the accepted full-index diff byte for byte. Review revisions added tests only. 5,364 Core unit and 12 integration tests passed including 22 focused unit cases. Ruff check, format check and Git diff check passed. Separate direct Grok 4.7 High XPR accepted design in two rounds, plan in one and source in two. Declared-manual review records replayed successfully. Effort tracking includes prior 6.90 agent-hours, elapsed author time and separate reviewer durations. See effort.log for running totals against the 19-hour cap.

    matching: dict[ReviewLevel, list[str]] = {level: [] for level in levels}
    for identity, item in sorted(retained.items()):
        if (
            item.review.level in matching
            and item.review.assurance in policy.documents.assurances
            and _matches(doc, item, digest)
        ):
            matching[item.review.level].append(identity)
    refs = tuple(identity for group in matching.values() for identity in group)
    missing = tuple(level for level, group in matching.items() if not group)
        }
    )
    blobs = {
        path: rewrite_metadata(raw, generated, schema=schema)
        if raw is not None
        else None
        for path, raw in sorted(authored.items())
        if path != view_path
        "origin": lifecycle.graduation.source_id,
        "files": sorted(
            path.removeprefix(directory)
            for path in (
                set(retained_paths) | {p for p, v in blobs.items() if v is not None}
            )
            if path.startswith(directory)
        ),
        "expansions": details["Expansions"],
        "trips": details["Trips"],
END OF EVIDENCE 1458. Include end marker 1458 in verdict.
