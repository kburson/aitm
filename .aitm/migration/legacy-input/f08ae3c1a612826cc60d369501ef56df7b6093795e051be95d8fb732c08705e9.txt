Formal direct independent Grok 4.7 High XPR of kburson/aitm PR #1453 for #1448. Author and responder Codex. Round 1. Review exact passing head e88a780c894cb1ee03d46357f359fcfb5d8dd7ea tree aa105a18a2eebc9440158d557aca89e2a87086c2 base 721d09fd50702ac5f7df43372734320aef3b369e. Explicitly assess the CI workflow change and state your disposition on routing only this new test file to the current Core lane. Legacy Core at ad86ece8 has no projection_recovery module. Trusted verifier needs the independently reviewed tree and runs after the verdict. Assess full diff for correctness, scope, regressions, tests and conformance to both accepted artifacts. No tools, delegation or external access. Answer under 400 words, explicit ACCEPT or REVISE naming exact head and tree, findings with IDs or explicitly none. Accept only if all material issues resolved. Confirm last packet sentinel to establish completeness.
STORY
---
schema: "aitm.story/v0"
id: 1448
title: "[Defect] Verify Backlog acknowledgement through a separate Project reader"
kind: "defect"
state: "review"
issue: "https://github.com/kburson/aitm/issues/1448"
parent: null
rank: 130
priority: "P0"
children: []
blocking: [1402]
blocked-by: []
created: "2026-12-25T03:12:50Z"
updated: "2026-12-25T07:51:55Z"
last-branch: "planning"
estimate: {"agent-hours": 3, "size": "M"}
origin: "https://github.com/kburson/aitm/issues/1402"
files: {"draft": null, "events": "events.jsonl", "design": ["design/reader.md"], "plan": ["plan/reader.md", "plan/direct-review.md", "plan/delivery-checklist.md"], "attachments": []}
expansions: []
trips: []
---

# [Defect] Verify Backlog acknowledgement through a separate Project reader

Blocks #1402 · P0 · Rank 130 · M · Estimate 3 agent-hours

## Failure

The bot read empty public Project metadata through REST. That does not authenticate a populated issue, item, field value or the writer’s receipt. The prior continuous replay supplied synthetic authority.

## Smallest deliverable

Use the existing projection reader contract to check one published binding against an independent authenticated observation and the durable acknowledgement. Match issue, item, field, option, actor grant, request digest and revision.

## Independent acceptance

With an isolated populated fixture, accept one current acknowledgement. Reject a substituted item, stale revision, missing receipt, incomplete response and writer self-attestation. Confirm a pending operation stays in Backlog until verified. Count zero reader writes.

Attach a failing baseline and passing replay with exact build, pinned inputs, observed effects and measured effort. Start with isolated tests. This defect alone cannot close #1402.

## Stop conditions

Stop if the available read transport cannot establish the required facts. No token expansion, production reads, writer changes or status shortcuts. A hosted populated read remains a separate milestone check. An unavailable observation is a failed check. Stop at four agent-hours per defect including reviews. Report the failing boundary and seek owner direction before expanding scope.

## Review gates

- [x] Grok XPR accepted the exact story design.
- [x] Separate Grok XPR accepted the exact implementation plan before implementation.
- [ ] Grok XPR accepted each PR at its current head before merge. Verify required CI and independent reviews. Renew review after changes.

Advisory consultations do not satisfy these gates. Owner authorized #1448 delivery using [formal direct sessions](plan/direct-review.md). See [delivery record](plan/delivery-checklist.md). No migration apply or cutover.

[Recovery milestones](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1402/plan/2026-12-25-recovery.md)
ACCEPTED DESIGN AND PLAN
# #1448 · Independent Backlog acknowledgement

## Scope

Supply one opt-in GitHub implementation of Core ProjectionReader to installed main on graduate resume. No Core, writer, issuer, credential, permission, default registration or lifecycle changes. A disconnected populated fixture proves the contract. Empty metadata and the existing writer helper cannot establish acknowledgement. No hosted or production reads, new story or #1402 completion. Reviews use user-selected direct sessions independent of provider.

## Trust and binding

The trusted operator supplies a frozen, independently approved Core Grant and disposable Scope, the positive independent reader account ID, current authorization check, read-only issuer evidence source and signature verifier, and authenticated read-only query exchange. Never source authority from the writer, command, receipt or observation. Scope pins the public fixture repository name and numeric ID, user Project ID, number and title, writer actor and fields. Require the reader to differ from the granted writer. Only the operator has authority to bind a distinct issuer verification key and the authenticated transport. A malicious operator or falsified trusted transport is outside the contract. Never accept a caller-supplied success flag or use an issuance claim as acknowledgement.

Resolve only exact equality of the entire validated published Binding including issue, operation, source, routing, transaction, policy, workflow and publication, in backlog with project-backlog action. Validate repository and namespace, actor, Project, Status field, issue node, item and Backlog option against the pinned scope and grant. Recheck active authorization and expiry before and after observation. Core verified also checks current publication and expiry. Unknown, revoked or unavailable evidence keeps the action pending.

## Durable evidence

Independently reconstruct the existing isolated operator's four ordered request payloads. Use Admit with Project and issue node followed by the three SET stages from Projection.stages for the bound publication, issue, operation and item, empty prior, Status Backlog and pinned option. Compute the expected final Owner revision and canonical digest of the ordered payloads using the existing digest function. These are data for comparison only. Never dispatch them.

Require one durable issuer record containing canonical Core Acknowledgement bytes and detached signature. Check exact validated grant including writer, expected digest and expected revision and authenticate the exact bytes with the independently pinned issuer verifier. Reject missing, ambiguous, malformed, substituted or writer-signed evidence. Re-read and authenticate current durable evidence around live readback. No cached positive decision. Each verification must obtain fresh facts.

## Current observation

Use one fixed GraphQL query with only the pinned item ID as variable, through a separate read-only port. Require a complete successful response including the authenticated viewer's numeric ID, exact item ID and unarchived state, open public Project coordinates, Issue type, issue node and number, repository name, numeric ID and public visibility. Require a complete fieldValues connection without pagination, exactly the two expected values in this narrow fixture, with typed fields, exact IDs, names, Status option ID and Backlog name, and final Owner revision text. Reject missing data, errors, truncation, duplicate or foreign values, malformed IDs including boolean numbers, and all mismatches. Unsupported richer fixtures stay unverified. No REST metadata fallback.

Only a complete current match produces Observation. Core remains responsible for clearing the returned pending action after all checks. The operation and Backlog lifecycle history remain unchanged. No eligibility shortcut, write method, automatic retry or status transition. This is point-in-time verification under cooperative control, with no atomic remote lock. Reverify before relying on the result.

## Proof

Exercise installed Core on an isolated published parent, with independently signed test evidence, populated query fixture and separate viewer. Verify exact pending action on rejection and removal on success, then invalidate a fact and require pending again. Count reader writes and compare publication tips. Synthetic credentials and responses establish isolated behavior only.

## Exact acceptance rules

- The approved grant and published binding must satisfy str(grant.repository) == binding.namespace == str(scope.repository_id). The binding repository is the pinned owner/name. No alternate decimal spellings.
- Build the published story from the exact GitHub issuer, issue number and publication commit. Use the bound operation and project-backlog action. The final Owner text from Projection.stages equals digest of the list containing the publication dump, action dump, item ID and edits consisting solely of the Status and pinned Backlog option pair. Acknowledgement.revision and the live Owner text must both equal this value. Independently, request_digest equals digest of the four ordered payload objects including queries and variables, starting with Admit, then SET pending Owner, SET Status, SET final Owner.
- Substituted item, stale revision, missing receipt, incomplete response and writer self-attestation each leave exactly project-backlog:<operation> pending. One current match returns Observation with the validated grant, complete true and revision equal to final Owner text. It removes that pending action. Invalidate a previously accepted fact and the exact action must be pending again. Record zero reader writes and unchanged publication tip throughout the disconnected proof.
# #1448 · Implementation plan for design cc6f1b2da4efc322b2220ddf3a32d97baad1df76ca73b98d7a6f0b11c6f8aede

1. Pin trunk 721d09fd50702ac5f7df43372734320aef3b369e and the installed writer-helper baseline. Obtain separate direct Grok 4.7 High acceptances for exact design and plan, verify durable planning records, admission, current ownership and unchanged base before implementation. Use codex/1448-reader. Stop at four agent-hours including reviews or on a required unsupported read. No new stories, production reads, credential expansion or writer changes.
2. Start red with isolated packages/aitm-github/tests/test_projection_reader.py. Inject a populated query, independently pinned Grant and Scope, viewer, authorization, issuer record lookup and verifier fakes. Drive Core verified. Exercise one valid receipt plus each binding, policy, actor, expiry and publication mismatch, substituted item or issue, stale revision, wrong option/field, malformed numeric IDs, query errors, duplicates, missing and incomplete data, reader equal to writer, forged signature, missing or conflicting receipt, wrong request digest, mid-read revocation or receipt replacement. Assert only the fixed query with pinned variable, zero mutations and no cached acceptance.
3. Add packages/aitm-github/src/aitm_github/projection_reader.py. Implement resolve, active, receipt, authenticate and observe with exact validated grant and complete binding equality in Backlog. Require a distinct pinned authenticated viewer and trusted issuer independent of writer. Derive the one expected acknowledgement from the existing operator Admit payload, Projection.stages and SET payloads for empty prior, pending Owner revision, Status Backlog and final Owner revision. Compare canonical bytes, digest of all four ordered requests and detached signature via injected independent verifier. Require one durable record before and after readback. Use a single fixed read query for item, viewer, public Project, Issue, repository and complete two-field values per design. Fail closed on malformed, unavailable or ambiguous evidence. No changes to Core, transport credentials, existing operators or writers.
4. Run provider suite, lint, formatting and external call guard. Build offline wheels and check installed imports. Use file-only Git and network denial. Rehearse with installed graduate resume on an isolated published synthetic parent from the #1447 fixture method. Capture the actual Core Binding while returning no grant. Check pending project-backlog for the exact operation. Independently prepare populated fixture data, canonical four-payload digest and durable acknowledgement with a separate test issuer signing key. Pin a distinct simulated authenticated viewer. Verify installed rejection for substituted item, stale revision, missing receipt, incomplete response, writer-signed evidence, self-viewer and incorrect digest. Require verified publication, unchanged Backlog and pending action for each refusal. Accept the exact match, require only the projection pending action to disappear, then repeat with stale evidence to prove no sticky credit. Count zero reader writes, check read-only evidence and unchanged Git tips. Preserve sanitized replay, failing baseline, build hashes, inputs, counts and measured effort. Never publish secrets or claim hosted access.
5. Open one PR into trunk, pin head and tree, record SAR, all applicable CI and trusted verification. Obtain separate formal Grok 4.7 High XPR on the passing PR head, retaining each round on planning. Revalidate on drift. Merge only after gates pass. Verify landed tree, sign retrospective with cost coverage, reconcile issue, linked PR and Project, and release story resources. Keep #1402 open.

## Required details for steps 2–4

- Red cases explicitly include one extra foreign field, truncated fieldValues, unpinned viewer, archived item, closed Project, non-public repository and Project. Route the new test file through the candidate Core job in .github/workflows/github-provider.yml alongside other candidate-only tests because the private legacy pin ad86ece8 lacks projection_recovery. Preserve existing coverage. Include this routing in PR review.
- Implement observe using the new fixed item-ID query without calling _read. Convert malformed input, failed reads, verification errors and dependency exceptions into false or None on rejection. No exception should escape the reader and suppress the pending result.
- Build all four stored payload objects in memory as comparison data only. Never call the operator writer or submit Admit or SET. Digest those ordered objects with the existing digest function, separately from the final Owner revision, and verify the detached signature over canonical acknowledgement bytes with the independent issuer verifier. Count any attempted mutation as a write and fail on any nonzero count.
- Capture Core's actual binding first. Continue only when binding.namespace == str(grant.repository) == str(scope.repository_id), with repository name, public visibility and numeric pins verified and grant.binding equal on every field to the captured publication. If incompatible, record the boundary and stop. Leave Core at wheel SHA-256 8aed8880e9879ef819130774b565ef25183c6476109629dfb9d2766bc86ced14.
FULL CANDIDATE
diff --git a/.github/workflows/github-provider.yml b/.github/workflows/github-provider.yml
index 36655ccee414cc2a1dbe910664ae148031870353..65fb5e3e0abe781d5db776a1131467e76be13c85 100644
--- a/.github/workflows/github-provider.yml
+++ b/.github/workflows/github-provider.yml
@@ -50,7 +50,7 @@ jobs:
           uv pip check --python "$py"
           metrics=packages/aitm-github/tests/test_metrics_projection.py
           housekeeping=packages/aitm-github/tests/test_housekeeping.py
-          "$py" -m pytest -q packages/aitm-github/tests --ignore=packages/aitm-github/tests/test_local_inputs.py --ignore="$metrics" --ignore="$housekeeping" --ignore=packages/aitm-github/tests/test_project24.py --ignore=packages/aitm-github/tests/test_live_housekeeping.py --ignore=packages/aitm-github/tests/test_ordered.py
+          "$py" -m pytest -q packages/aitm-github/tests --ignore=packages/aitm-github/tests/test_local_inputs.py --ignore="$metrics" --ignore="$housekeeping" --ignore=packages/aitm-github/tests/test_project24.py --ignore=packages/aitm-github/tests/test_live_housekeeping.py --ignore=packages/aitm-github/tests/test_ordered.py --ignore=packages/aitm-github/tests/test_projection_reader.py
           "$py" -I - <<'PYTHON'
           from aitm_github.project import metrics_preview
           try:
@@ -63,4 +63,4 @@ jobs:
       - name: Verify installed provider against candidate Core metrics, housekeeping and local inputs
         run: |
           export PYTHONPATH="$PWD/packages/aitm-core/src"
-          "$RUNNER_TEMP/venv/bin/python" -m pytest -q packages/aitm-github/tests/test_local_inputs.py packages/aitm-github/tests/test_metrics_projection.py packages/aitm-github/tests/test_housekeeping.py packages/aitm-github/tests/test_project24.py packages/aitm-github/tests/test_live_housekeeping.py packages/aitm-github/tests/test_ordered.py
+          "$RUNNER_TEMP/venv/bin/python" -m pytest -q packages/aitm-github/tests/test_local_inputs.py packages/aitm-github/tests/test_metrics_projection.py packages/aitm-github/tests/test_housekeeping.py packages/aitm-github/tests/test_project24.py packages/aitm-github/tests/test_live_housekeeping.py packages/aitm-github/tests/test_ordered.py packages/aitm-github/tests/test_projection_reader.py
diff --git a/packages/aitm-github/src/aitm_github/projection_reader.py b/packages/aitm-github/src/aitm_github/projection_reader.py
new file mode 100644
index 0000000000000000000000000000000000000000..76c2dcf658d7284c92ad1523d76ef3d398783f8a
--- /dev/null
+++ b/packages/aitm-github/src/aitm_github/projection_reader.py
@@ -0,0 +1,210 @@
+"""Read-only evidence for one published public disposable Backlog projection."""
+
+from collections.abc import Callable, Sequence
+from dataclasses import dataclass
+from time import time
+
+from aitm_core.models.config import BacklogIssuer
+from aitm_core.providers.backlog import ActionKey, IssueRef, PublishedStory
+from aitm_core.providers.projection_recovery import (
+    Acknowledgement,
+    Binding,
+    Grant,
+    Observation,
+)
+
+from .host import Scope
+from .project import OWNER, SET, Projection
+from .source import digest, positive
+
+QUERY = """query BacklogItem($id:ID!){
+ viewer{databaseId}
+ node(id:$id){... on ProjectV2Item{
+  id isArchived project{id number title public closed}
+  content{__typename ... on Issue{id number repository{databaseId nameWithOwner visibility}}}
+  fieldValues(first:100){totalCount pageInfo{hasNextPage} nodes{
+   __typename
+   ... on ProjectV2ItemFieldSingleSelectValue{
+    optionId name field{... on ProjectV2FieldCommon{id name}}}
+   ... on ProjectV2ItemFieldTextValue{
+    text field{... on ProjectV2FieldCommon{id name}}}
+  }}
+ }}
+}"""
+
+# The operator's original request bytes are comparison data only.
+_ADMIT = """mutation Admit($project:ID!,$content:ID!){
+ addProjectV2ItemById(input:{projectId:$project,contentId:$content}){item{id}}}"""
+
+
+def _expected(scope: Scope, grant: Grant) -> Acknowledgement:
+    b = grant.binding
+    issuer = BacklogIssuer(
+        backlog="github",
+        backlog_repository=b.repository,
+        numbering_namespace=b.namespace,
+    )
+    publication = PublishedStory(
+        issue=IssueRef(issuer=issuer, number=b.issue), planning_commit=b.publication
+    )
+    action = ActionKey(operation_id=b.operation, action_id=b.action)
+    projection = Projection(publication, action, grant.item, (), status="Backlog")
+    steps = projection.stages(
+        {"Status": {"options": [{"name": "Backlog", "id": grant.option}]}}
+    )
+    fields = dict(scope.fields)
+    requests = [
+        dict(
+            query=_ADMIT,
+            variables=dict(project=grant.project, content=grant.issue_node),
+        )
+    ]
+    for name, value, _ in steps[1:]:
+        kind = "text" if name == OWNER else "singleSelectOptionId"
+        requests.append(
+            dict(
+                query=SET,
+                variables=dict(
+                    project=grant.project,
+                    item=grant.item,
+                    field=fields[name],
+                    value={kind: value},
+                ),
+            )
+        )
+    return Acknowledgement(
+        grant=grant, revision=steps[-1][2][OWNER], request_digest=digest(requests)
+    )
+
+
+def _matches(response, scope: Scope, viewer: int, ack: Acknowledgement) -> bool:
+    grant = ack.grant
+    data = response["data"]
+    node = data["node"]
+    project = node["project"]
+    issue = node["content"]
+    repo = issue["repository"]
+    values = node["fieldValues"]
+    rows = values["nodes"]
+    owner = dict(scope.fields)[OWNER]
+    return (
+        "errors" not in response
+        and positive(data["viewer"]["databaseId"])
+        and data["viewer"]["databaseId"] == viewer
+        and node["id"] == grant.item
+        and node["isArchived"] is False
+        and project["id"] == grant.project
+        and project["public"] is True
+        and project["closed"] is False
+        and project["title"] == scope.project_title
+        and positive(project["number"])
+        and project["number"] == scope.project_number
+        and issue["__typename"] == "Issue"
+        and issue["id"] == grant.issue_node
+        and positive(issue["number"])
+        and issue["number"] == grant.binding.issue
+        and repo["nameWithOwner"] == scope.repository
+        and repo["visibility"] == "PUBLIC"
+        and positive(repo["databaseId"])
+        and repo["databaseId"] == grant.repository
+        and values["pageInfo"]["hasNextPage"] is False
+        and positive(values["totalCount"])
+        and values["totalCount"] == 2
+        and type(rows) is list
+        and len(rows) == 2
+        and dict(
+            __typename="ProjectV2ItemFieldTextValue",
+            field=dict(id=owner, name=OWNER),
+            text=ack.revision,
+        )
+        in rows
+        and dict(
+            __typename="ProjectV2ItemFieldSingleSelectValue",
+            field=dict(id=grant.field, name="Status"),
+            optionId=grant.option,
+            name="Backlog",
+        )
+        in rows
+    )
+
+
+@dataclass(frozen=True)
+class BacklogReader:
+    """Operator-injected ProjectionReader. The operator independently pins
+    the writer grant, distinct authenticated reader, and issuer verifier.
+    Records must return all current durable (body, signature) pairs for the
+    grant. Only the issuer's key is trusted. Never wire writer callbacks here.
+    """
+
+    scope: Scope
+    grant: Grant
+    viewer: int
+    authorized: Callable[[Grant], bool]
+    records: Callable[[Grant], Sequence[tuple[bytes, bytes]]]
+    verify: Callable[[bytes, bytes], bool]
+    read: Callable[[str, dict], dict]
+
+    def resolve(self, binding: Binding) -> Grant | None:
+        if self.active(self.grant) and self.grant.binding == binding:
+            return self.grant
+        return None
+
+    def active(self, grant: Grant) -> bool:
+        try:
+            b = grant.binding
+            return (
+                type(grant) is Grant
+                and Grant.model_validate(grant) == self.grant == grant
+                and b.state == "backlog"
+                and b.repository == self.scope.repository
+                and str(grant.repository)
+                == b.namespace
+                == str(self.scope.repository_id)
+                and grant.actor == self.scope.actor_id
+                and positive(self.viewer)
+                and grant.actor != self.viewer
+                and grant.project == self.scope.project
+                and grant.field == dict(self.scope.fields)["Status"]
+                and self.authorized(grant) is True
+                and grant.expires > time()
+            )
+        except Exception:
+            # A failed authority dependency must leave installed recovery pending.
+            return False
+
+    def receipt(self, grant: Grant) -> Acknowledgement | None:
+        try:
+            if not self.active(grant):
+                return None
+            expected = _expected(self.scope, grant)
+            ((body, signature),) = self.records(grant)
+            if (
+                type(body) is bytes
+                and type(signature) is bytes
+                and signature
+                and body == expected.model_dump_json().encode()
+                and self.verify(body, signature) is True
+            ):
+                return expected
+        except Exception:
+            return None
+        return None
+
+    def authenticate(self, receipt: Acknowledgement) -> bool:
+        return type(receipt) is Acknowledgement and self.receipt(self.grant) == receipt
+
+    def observe(self, grant: Grant) -> Observation | None:
+        try:
+            ack = self.receipt(grant)
+            if ack is None:
+                return None
+            response = self.read(QUERY, {"id": grant.item})
+            if (
+                _matches(response, self.scope, self.viewer, ack)
+                and self.authenticate(ack)
+                and self.active(grant)
+            ):
+                return Observation(grant=grant, revision=ack.revision, complete=True)
+        except Exception:
+            return None
+        return None
diff --git a/packages/aitm-github/tests/test_projection_reader.py b/packages/aitm-github/tests/test_projection_reader.py
new file mode 100644
index 0000000000000000000000000000000000000000..5ef23292d2d1d40cbbe7659beb04e9c7c9daecdc
--- /dev/null
+++ b/packages/aitm-github/tests/test_projection_reader.py
@@ -0,0 +1,289 @@
+"""Isolated evidence for the independent Backlog reader."""
+
+from dataclasses import replace
+from unittest.mock import Mock
+
+import pytest
+from aitm_core.providers.projection_recovery import (
+    Acknowledgement,
+    Binding,
+    Grant,
+    verified,
+)
+from test_host import scope
+
+from aitm_github.project import SET
+from aitm_github.projection_reader import QUERY, BacklogReader
+from aitm_github.source import digest
+
+
+def published():
+    return Binding(
+        routing="a" * 64,
+        repository=scope().repository,
+        namespace="42",
+        issue=1,
+        source="b" * 64,
+        operation="op",
+        transaction="tx",
+        publication="c" * 40,
+        policy="d" * 64,
+        workflow="e" * 64,
+        state="backlog",
+    )
+
+
+def fixture(grant):
+    """Independent fixture matching the operator's four recorded payloads."""
+    b = grant.binding
+    pub = dict(
+        version=1,
+        issue=dict(
+            version=1,
+            issuer=dict(
+                backlog="github",
+                backlog_repository=b.repository,
+                numbering_namespace=b.namespace,
+            ),
+            number=b.issue,
+        ),
+        planning_commit=b.publication,
+    )
+    action = dict(version=1, operation_id=b.operation, action_id="project-backlog")
+    revision = digest([pub, action, grant.item, [["Status", "backlog"]]])
+    owner = "Owner revision-id"
+    requests = [
+        dict(
+            query="""mutation Admit($project:ID!,$content:ID!){
+ addProjectV2ItemById(input:{projectId:$project,contentId:$content}){item{id}}}""",
+            variables=dict(project="project", content="N1"),
+        )
+    ]
+    for field, value in [
+        (owner, {"text": "pending-" + revision}),
+        ("Status-id", {"singleSelectOptionId": "backlog"}),
+        (owner, {"text": revision}),
+    ]:
+        requests.append(
+            dict(
+                query=SET,
+                variables=dict(project="project", item="I1", field=field, value=value),
+            )
+        )
+    ack = Acknowledgement(
+        grant=grant, revision=revision, request_digest=digest(requests)
+    )
+    values = [
+        dict(
+            __typename="ProjectV2ItemFieldTextValue",
+            field=dict(id=owner, name="Owner revision"),
+            text=revision,
+        ),
+        dict(
+            __typename="ProjectV2ItemFieldSingleSelectValue",
+            field=dict(id="Status-id", name="Status"),
+            optionId="backlog",
+            name="Backlog",
+        ),
+    ]
+    node = dict(
+        id="I1",
+        isArchived=False,
+        project=dict(
+            id="project",
+            number=25,
+            title=scope().project_title,
+            public=True,
+            closed=False,
+        ),
+        content=dict(
+            __typename="Issue",
+            id="N1",
+            number=1,
+            repository=dict(
+                databaseId=42, nameWithOwner=b.repository, visibility="PUBLIC"
+            ),
+        ),
+        fieldValues=dict(nodes=values, pageInfo=dict(hasNextPage=False), totalCount=2),
+    )
+    return ack, dict(data=dict(viewer=dict(databaseId=8), node=node))
+
+
+@pytest.fixture
+def port():
+    g = Grant(
+        binding=published(),
+        actor=7,
+        repository=42,
+        issue_node="N1",
+        project="project",
+        item="I1",
+        field="Status-id",
+        option="backlog",
+        expires=4000000000,
+    )
+    ack, response = fixture(g)
+    raw = ack.model_dump_json().encode()
+    return BacklogReader(
+        scope(),
+        g,
+        8,
+        Mock(return_value=True),
+        Mock(return_value=[(raw, b"issuer")]),
+        Mock(side_effect=lambda body, sig: body == raw and sig == b"issuer"),
+        Mock(return_value=response),
+    )
+
+
+def valid(port):
+    return verified(port, published(), lambda: True)
+
+
+def test_current_and_recheck(port):
+    assert valid(port)
+    port.read.assert_called_once_with(QUERY, {"id": "I1"})
+    assert QUERY.lstrip().startswith("query ") and "mutation" not in QUERY
+    port.read.return_value["data"]["node"]["fieldValues"]["nodes"][0]["text"] = "stale"
+    assert not valid(port)
+
+
+@pytest.mark.parametrize(
+    "path,value",
+    [
+        ("viewer.databaseId", 7),
+        ("viewer.databaseId", 9),
+        ("node.id", "I2"),
+        ("node.isArchived", True),
+        ("node.project.id", "other"),
+        ("node.project.closed", True),
+        ("node.project.public", False),
+        ("node.project.number", True),
+        ("node.project.title", "other"),
+        ("node.content.__typename", "PullRequest"),
+        ("node.content.id", "other"),
+        ("node.content.number", True),
+        ("node.content.repository.visibility", "PRIVATE"),
+        ("node.content.repository.databaseId", 43),
+        ("node.content.repository.nameWithOwner", "other"),
+        ("node.fieldValues.pageInfo.hasNextPage", True),
+        ("node.fieldValues.totalCount", 3),
+        ("node.fieldValues.nodes.0.text", "stale"),
+        ("node.fieldValues.nodes.1.field.id", "foreign"),
+        ("node.fieldValues.nodes.1.name", "Done"),
+        ("node.fieldValues.nodes.1.optionId", "other"),
+        ("node.fieldValues.nodes.0.field.name", "foreign"),
+        ("node.fieldValues.nodes.0.__typename", "Other"),
+        ("node.fieldValues.nodes", None),
+    ],
+)
+def test_observation_mismatch(port, path, value):
+    row = port.read.return_value["data"]
+    *keys, last = path.split(".")
+    for key in keys:
+        row = row[int(key) if key.isdigit() else key]
+    row[last] = value
+    assert not valid(port)
+
+
+@pytest.mark.parametrize(
+    "mode", ["duplicate", "foreign", "missing", "errors", "metadata"]
+)
+def test_incomplete(port, mode):
+    response = port.read.return_value
+    values = response["data"]["node"]["fieldValues"]
+    rows = values["nodes"]
+    if mode == "duplicate":
+        rows[1] = rows[0]
+    if mode == "foreign":
+        rows.append({"field": {"id": "foreign"}})
+        values["totalCount"] = 3
+    if mode == "missing":
+        rows.pop()
+    if mode == "errors":
+        response["errors"] = [{"message": "partial"}]
+    if mode == "metadata":
+        response["data"].pop("node")
+    assert not valid(port)
+
+
+@pytest.mark.parametrize(
+    "field,value",
+    [
+        ("actor", 8),
+        ("repository", 43),
+        ("project", "other"),
+        ("expires", 1),
+        ("field", "foreign"),
+        ("item", "other"),
+        ("option", "other"),
+        ("issue_node", "N2"),
+    ],
+)
+def test_grant(port, field, value):
+    assert not valid(replace(port, grant=port.grant.model_copy(update={field: value})))
+
+
+def test_authority(port):
+    assert not valid(replace(port, viewer=7))
+    assert not verified(
+        port, published().model_copy(update={"policy": "f" * 64}), lambda: True
+    )
+    assert not verified(port, published(), lambda: False)
+    for field, value in [
+        ("namespace", "0042"),
+        ("state", "dev"),
+        ("repository", "other"),
+    ]:
+        binding = published().model_copy(update={field: value})
+        grant = port.grant.model_copy(update={"binding": binding})
+        assert replace(port, grant=grant).resolve(binding) is None
+
+
+@pytest.mark.parametrize(
+    "mode",
+    [
+        "missing",
+        "duplicate",
+        "writer",
+        "malformed",
+        "digest",
+        "revision",
+        "replaced",
+        "revoked",
+    ],
+)
+def test_receipt(port, mode):
+    ((raw, sig),) = port.records.return_value
+    if mode == "missing":
+        port.records.return_value = []
+    if mode == "duplicate":
+        port.records.return_value *= 2
+    if mode == "writer":
+        port.records.return_value = [(raw, b"writer")]
+    if mode == "malformed":
+        port.records.return_value = [(raw + b" ", sig)]
+    if mode in ("digest", "revision"):
+        key = "request_digest" if mode == "digest" else mode
+        bad = Acknowledgement.model_validate_json(raw).model_copy(
+            update={key: "f" * 64}
+        )
+        port.records.return_value = [(bad.model_dump_json().encode(), sig)]
+        port.verify.side_effect = None
+        port.verify.return_value = True
+    if mode in ("replaced", "revoked"):
+
+        def drift(*_):
+            if mode == "replaced":
+                port.records.return_value = []
+            else:
+                port.authorized.return_value = False
+            return port.read.return_value
+
+        port.read.side_effect = drift
+    assert not valid(port)
+
+
+@pytest.mark.parametrize("dependency", ["authorized", "records", "verify", "read"])
+def test_unavailable(port, dependency):
+    getattr(port, dependency).side_effect = LookupError()
+    assert not valid(port)
CORE CONTRACT AND PROJECTION
"""Read-only recovery of an externally acknowledged graduation projection."""

from collections.abc import Callable
from time import time
from typing import Annotated, Literal, Protocol

from pydantic import BaseModel, ConfigDict, Field

from aitm_core.models.config import Oid
from aitm_core.models.events import DIGEST

Text = Annotated[str, Field(pattern=r"^\S+$")]
Number = Annotated[int, Field(gt=0)]


class _Fact(BaseModel):
    model_config = ConfigDict(
        strict=True, extra="forbid", frozen=True, revalidate_instances="always"
    )


class Binding(_Fact):
    routing: DIGEST
    repository: Text
    namespace: Text
    issue: Number
    source: DIGEST
    operation: Text
    transaction: Text
    publication: Oid
    policy: DIGEST
    workflow: DIGEST
    state: Text
    action: Literal["project-backlog"] = "project-backlog"


class Grant(_Fact):
    binding: Binding
    actor: Number
    repository: Number
    issue_node: Text
    project: Text
    item: Text
    field: Text
    option: Text
    expires: Number


class Acknowledgement(_Fact):
    grant: Grant
    revision: Text
    request_digest: DIGEST


class Observation(_Fact):
    grant: Grant
    revision: Text
    complete: bool


class ProjectionReader(Protocol):
    """Trusted installed authority independent of caller and identity provider."""

    def resolve(self, binding: Binding) -> Grant | None:
        """Look up the authorized mapping for this exact publication."""
        ...

    def active(self, grant: Grant) -> bool: ...
    def receipt(self, grant: Grant) -> Acknowledgement | None: ...
    def authenticate(self, receipt: Acknowledgement) -> bool:
        """Verify request digest and exact durable acknowledgement at the issuer."""
        ...

    def observe(self, grant: Grant) -> Observation | None:
        """Read authenticated current coordinates and revision without writing."""
        ...


def verified(
    reader: ProjectionReader, binding: Binding, current: Callable[[], bool]
) -> bool:
    grant = reader.resolve(binding)
    if (
        type(grant) is not Grant
        or Grant.model_validate(grant).binding != binding
        or str(grant.repository) != binding.namespace
        or grant.expires <= time()
        or reader.active(grant) is not True
    ):
        return False
    ack = reader.receipt(grant)
    if (
        type(ack) is not Acknowledgement
        or Acknowledgement.model_validate(ack).grant != grant
        or reader.authenticate(ack) is not True
    ):
        return False
    live = reader.observe(grant)
    return (
        type(live) is Observation
        and Observation.model_validate(live).grant == grant
        and live.complete
        and live.revision == ack.revision
        and current()
        and reader.active(grant) is True
        and grant.expires > time()
    )
    action: ActionKey
    item: str
    before: tuple[tuple[str, str | float], ...]
    status: str | None = None
    metrics: tuple[Metric, ...] = ()

    def stages(self, fields):
        state = dict(self.before)
        check(
            len(state) == len(self.before) and set(state) <= FIELDS.keys() and self.item
        )
        check(len({m.name for m in self.metrics}) == len(self.metrics))
        edits = []
        if self.status is not None:
            options = [
                o["id"] for o in fields["Status"]["options"] if o["name"] == self.status
            ]
            check(len(options) == 1, "unknown-status")
            edits.append(("Status", options[0]))
        for m in self.metrics:
            value = m.number()
            coverage = m.name + " coverage"
            edits.extend(
                [(coverage, "Pending"), (m.name, value), (coverage, m.coverage)]
            )
        check(edits, "empty-update")
        revision = digest(
            [self.publication.model_dump(), self.action.model_dump(), self.item, edits]
        )
        steps = [(None, None, state.copy())]
        for key, value in [(OWNER, "pending-" + revision), *edits, (OWNER, revision)]:
            if state.get(key) == value:
                continue
            if value is None:
                state.pop(key, None)
            else:
                state[key] = value
            steps.append((key, value, state.copy()))
        return steps


def _read(host, item, issue):
    node = host.query(ITEM, id=item)["node"]
    check(node and node["project"]["id"] == host.scope.project)
    content = node["content"]
    check(
        content
ADD = """mutation Admit($project:ID!,$content:ID!){
 addProjectV2ItemById(input:{projectId:$project,contentId:$content}){item{id}}}"""
OBSERVATIONS AND AUTHENTICATED CHECKS
Installed writer helper _read, requested I1, returned node other, no receipt or independent viewer. Values returned: {'Status': 'backlog', 'Owner revision': 'stale'}
Metadata-only input has no issue, item, field values or authenticated receipt. Existing helper is not a ProjectionReader.
8aed8880e9879ef819130774b565ef25183c6476109629dfb9d2766bc86ced14  aitm_core-0.1.0-py3-none-any.whl
fff89dc19806922127f8cef9ca00dc9a73977cc18162e969e72018abf9c19afa  aitm_github-0.2.0-py3-none-any.whl
Network denied, Python 3.13.9 -IB. Core projection_recovery.py and GitHub project.py matched trunk 721d09fd50702ac5f7df43372734320aef3b369e byte for byte.
# #1448 · Installed reader verification

25 December 2026 UTC, 07:24 through 07:39 including document reviews, about 15 minutes elapsed to replay. [Failing baseline](baseline.txt) on trunk 721d09fd50702ac5f7df43372734320aef3b369e. The existing writer helper accepted values from the wrong returned item. The initial new test collection failed with ModuleNotFoundError for aitm_github.projection_reader. Candidate e88a780c894cb1ee03d46357f359fcfb5d8dd7ea passed 51 new isolated cases and all 654 installed provider tests, Ruff checks, formatting and external call guard.

[Installed wheels](evidence/wheels.txt) · [Packages](evidence/packages.txt) · [Driver](evidence/replay.py) · [Redacted results](evidence/results.json) · [Evidence checksums](evidence/SHA256SUMS)

## Method

Use Python 3.13.9, uv build --offline --package aitm-core --wheel and uv build --offline --wheel --no-sources packages/aitm-github. Install both wheels with pytest into a fresh environment. The Core wheel matched the prior pin byte for byte. Use python -IB under macOS sandbox-exec with network denied, fresh HOME and TMPDIR, only required executable paths, GIT_CONFIG_GLOBAL=/dev/null, GIT_CONFIG_NOSYSTEM=1, GIT_ALLOW_PROTOCOL=file and GIT_TERMINAL_PROMPT=0. Check imports resolve inside the environment.

Prepare a fresh synthetic parent with the [#1447 fixture instructions](../../1447/plan/replay.md), its pinned wheels and setup, send and recover phases. Its one local simulated issue create is setup only. All subsequent operations use the candidate installation. Run the driver with absolute candidate packages/aitm-github/tests, the prepared fixture folder and each phase name. Capture the installed graduate resume binding using capture, returning no grant. It yielded exactly project-backlog for the published operation. The repository name and decimal namespace matched repository 42. The lifecycle was Backlog.

Generate separate disposable Ed25519 test keys named issuer and writer with ssh-keygen in the fixture. Set allowed to principal issuer followed by only the issuer public key. Run seed to prepare a populated response and independently computed receipt using the candidate test fixture, plus a signed incorrect digest and a writer signature. Mark evidence files read-only. Signatures use namespace aitm-1448. Never send the in-memory payloads. Keep private keys and raw identity material outside the record.

Run substituted, stale, missing, incomplete, writer, self, digest, accepted and recheck in separate processes. The reader has only a simulated viewer query, independent issuer authentication and read-only evidence. Assert the exact pending list, invocation counts, unchanged evidence hashes and unchanged records tip. No hosted or production access.

## Result

Substituted item, stale Owner revision, missing receipt, truncated field connection, writer-signed acknowledgement, writer as viewer and issuer-signed wrong digest each kept exactly the original pending action. One current signed match cleared it. A fresh stale view restored pending. All runs verified publication of issue 1 with unchanged tip 183022c95df849938ea3b399826a988f687da274. Six simulated queries, zero mutations, zero reader writes. No lifecycle changes. The operator must supply trustworthy current authorization, issuer verification and authenticated transport. A populated hosted read is still a separate milestone.
{
  "issuer_grant": {
    "grant": {
      "actor": 7,
      "repository": 42,
      "issue_node": "N1",
      "project": "project",
      "item": "I1",
      "field": "Status-id",
      "option": "backlog",
      "expires": 1800000000
    },
    "revision": "2b08b62c2f6688488d97df421fbe6c0c40816269447d762e4a80df2b3b4b5017",
    "request_digest": "fb0c8e7129407d0ae8dc19b78008954b836296cf86bcc645b4e0f3c1439da1a5"
  },
  "binding": {
    "routing": "71c1e3e6e4636df94c89c6fa6da370628199ab25d88f61b29076e9f76fb654ad",
    "repository": "example/aitm-m2-524-fixture",
    "namespace": "42",
    "issue": 1,
    "source": "1a0e706357e993ad5b46dbe46a91f4a39ea5826fa72afa54f5d215a8a035cf00",
    "publication": "183022c95df849938ea3b399826a988f687da274",
    "policy": "ed39adb1d98d96bfbf646e30dc7df0249a8d5f4bfd59e0aa99e0ab2b6aaf0b6c",
    "workflow": "f9c4d2734b7caefc5f038be95bb7fec045bb1552715d50707b98bdcde1b61ca7",
    "state": "backlog",
    "action": "project-backlog"
  },
  "pins": {
    "binding": "cd5619cf8071fe7e8bf6339f82de4b6fcd12984d9a82119927ca0d84a6c6a4a2",
    "board": "505123f2106e061e939fdc77caca3e872599e68a07d3f4b956a098b5e4453b8b",
    "receipt": "6d731e9f9bc939dcb0e4668018bc833ec0473fff49953fc288da88673d06b7bb",
    "wrong": "b552d7253b56467b140e757a0e9300fd80016077cb01030cb4e0ceacfc62ed27",
    "issuer.pub": "4c8a406eb16eca7834df575fce5ee8e8915343eac5a70d4e980a7d72dc95afc7",
    "writer.pub": "e6e981c6b1223e368a0b6e7172829e3e2f534578fe8835ea4155977668e0ffc6"
  },
  "viewer": 8,
  "phases": [
    {
      "phase": "substituted",
      "publication": "verified",
      "tip": "183022c95df849938ea3b399826a988f687da274",
      "binding": "cd5619cf8071fe7e8bf6339f82de4b6fcd12984d9a82119927ca0d84a6c6a4a2",
      "pending": true,
      "exact_pending_checked": true,
      "queries": 1,
      "signature_checks": 3,
      "writes": 0,
      "evidence_unchanged": true
    },
    {
      "phase": "stale",
      "publication": "verified",
      "tip": "183022c95df849938ea3b399826a988f687da274",
      "binding": "cd5619cf8071fe7e8bf6339f82de4b6fcd12984d9a82119927ca0d84a6c6a4a2",
      "pending": true,
      "exact_pending_checked": true,
      "queries": 1,
      "signature_checks": 3,
      "writes": 0,
      "evidence_unchanged": true
    },
    {
      "phase": "missing",
      "publication": "verified",
      "tip": "183022c95df849938ea3b399826a988f687da274",
      "binding": "cd5619cf8071fe7e8bf6339f82de4b6fcd12984d9a82119927ca0d84a6c6a4a2",
      "pending": true,
      "exact_pending_checked": true,
      "queries": 0,
      "signature_checks": 0,
      "writes": 0,
      "evidence_unchanged": true
    },
    {
      "phase": "incomplete",
      "publication": "verified",
      "tip": "183022c95df849938ea3b399826a988f687da274",
      "binding": "cd5619cf8071fe7e8bf6339f82de4b6fcd12984d9a82119927ca0d84a6c6a4a2",
      "pending": true,
      "exact_pending_checked": true,
      "queries": 1,
      "signature_checks": 3,
      "writes": 0,
      "evidence_unchanged": true
    },
    {
      "phase": "writer",
      "publication": "verified",
      "tip": "183022c95df849938ea3b399826a988f687da274",
      "binding": "cd5619cf8071fe7e8bf6339f82de4b6fcd12984d9a82119927ca0d84a6c6a4a2",
      "pending": true,
      "exact_pending_checked": true,
      "queries": 0,
      "signature_checks": 1,
      "writes": 0,
      "evidence_unchanged": true
    },
    {
      "phase": "self",
      "publication": "verified",
      "tip": "183022c95df849938ea3b399826a988f687da274",
      "binding": "cd5619cf8071fe7e8bf6339f82de4b6fcd12984d9a82119927ca0d84a6c6a4a2",
      "pending": true,
      "exact_pending_checked": true,
      "queries": 1,
      "signature_checks": 3,
      "writes": 0,
      "evidence_unchanged": true
    },
    {
      "phase": "digest",
      "publication": "verified",
      "tip": "183022c95df849938ea3b399826a988f687da274",
      "binding": "cd5619cf8071fe7e8bf6339f82de4b6fcd12984d9a82119927ca0d84a6c6a4a2",
      "pending": true,
      "exact_pending_checked": true,
      "queries": 0,
      "signature_checks": 0,
      "writes": 0,
      "evidence_unchanged": true
    },
    {
      "phase": "accepted",
      "publication": "verified",
      "tip": "183022c95df849938ea3b399826a988f687da274",
      "binding": "cd5619cf8071fe7e8bf6339f82de4b6fcd12984d9a82119927ca0d84a6c6a4a2",
      "pending": false,
      "exact_pending_checked": true,
      "queries": 1,
      "signature_checks": 4,
      "writes": 0,
      "evidence_unchanged": true
    },
    {
      "phase": "recheck",
      "publication": "verified",
      "tip": "183022c95df849938ea3b399826a988f687da274",
      "binding": "cd5619cf8071fe7e8bf6339f82de4b6fcd12984d9a82119927ca0d84a6c6a4a2",
      "pending": true,
      "exact_pending_checked": true,
      "queries": 1,
      "signature_checks": 3,
      "writes": 0,
      "evidence_unchanged": true
    }
  ]
}
{"parents":["721d09fd50702ac5f7df43372734320aef3b369e","e88a780c894cb1ee03d46357f359fcfb5d8dd7ea"],"sha":"56566722e0149949c08dc3c4b8b286f57f3188f0","tree":"aa105a18a2eebc9440158d557aca89e2a87086c2"}
[{"link":"https://github.com/kburson/aitm/actions/runs/51748757852/job/159982089308","name":"Core Python","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51748757845/job/159977862882","name":"aitm-ci","state":"SUCCESS","workflow":"CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51748757856/job/159977815564","name":"Integration cap and #1045 coverage floor","state":"SUCCESS","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51748757856/job/159977817055","name":"Build and archive the HTML coverage report","state":"SKIPPED","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51748757856/job/159977818602","name":"Refresh GitHub Pages","state":"SKIPPED","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51748757845/job/159977764715","name":"collect-evidence","state":"SUCCESS","workflow":"CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51748757852/job/159977367857","name":"Core wheel / Core wheel qualification","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51748757852/job/159976654232","name":"Core tests (git-1)","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51748757852/job/159976654116","name":"Core tests (unit)","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51748757852/job/159976654245","name":"Core tests (git-2)","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51748757852/job/159976654178","name":"Core tests (git-3)","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51748757852/job/159976654251","name":"Core tests (git-4)","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51748757852/job/159976654068","name":"Core Linux containment","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51748757854/job/159976599358","name":"Publish verified Core release","state":"SKIPPED","workflow":"Core release"},{"link":"https://github.com/kburson/aitm/actions/runs/51748757852/job/159976583819","name":"Core wheel / Core installed wheel (linux)","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51748757866/job/159976501675","name":"viewer","state":"SUCCESS","workflow":"Private viewer"},{"link":"https://github.com/kburson/aitm/actions/runs/51748757845/job/159976502292","name":"python","state":"SUCCESS","workflow":"CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51748757856/job/159976501571","name":"Measure core coverage","state":"SUCCESS","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51748757890/job/159976501231","name":"Core release checker fixtures","state":"SUCCESS","workflow":"Verify published Core"},{"link":"https://github.com/kburson/aitm/actions/runs/51748757845/job/159976502279","name":"quality","state":"SUCCESS","workflow":"CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51748757856/job/159976501237","name":"Collect full test inventory (linux)","state":"SUCCESS","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51748757845/job/159976502013","name":"file-checks","state":"SUCCESS","workflow":"CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51748757852/job/159976502531","name":"Core wheel / Core wheel artifact","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51748757852/job/159976502259","name":"Core test plan","state":"SUCCESS","workflow":"Core CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51748757856/job/159976501721","name":"Measure usage coverage","state":"SUCCESS","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51748757856/job/159976501588","name":"Measure tooling coverage","state":"SUCCESS","workflow":"Publish code coverage"},{"link":"https://github.com/kburson/aitm/actions/runs/51748757854/job/159976502170","name":"Core release candidate","state":"SUCCESS","workflow":"Core release"},{"link":"https://github.com/kburson/aitm/actions/runs/51748757845/job/159976502353","name":"python-base","state":"SUCCESS","workflow":"CI"},{"link":"https://github.com/kburson/aitm/actions/runs/51748757933/job/159976501322","name":"history","state":"SUCCESS","workflow":"Private history"},{"link":"https://github.com/kburson/aitm/actions/runs/51748757848/job/159976501031","name":"agent-cost","state":"SUCCESS","workflow":"Private Agent Cost"},{"link":"https://github.com/kburson/aitm/actions/runs/51748757877/job/159976501137","name":"github-provider","state":"SUCCESS","workflow":"Private GitHub provider"},{"link":"https://github.com/kburson/aitm/actions/runs/51748757891/job/159976501119","name":"tia","state":"SUCCESS","workflow":"Private TIA"},{"link":"https://github.com/kburson/aitm/actions/runs/51748757890/job/159976504484","name":"Core hosted published-wheel qualification","state":"SKIPPED","workflow":"Verify published Core"},{"link":"https://github.com/kburson/aitm/actions/runs/51748757890/job/159976503197","name":"Core released wheel (${{ matrix.host }})","state":"SKIPPED","workflow":"Verify published Core"}]
END-1448-1453
