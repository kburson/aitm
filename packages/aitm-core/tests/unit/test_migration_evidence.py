"""Reconcile explicitly selected v0 facts using only in-memory observations."""

import json
from hashlib import sha256
from types import SimpleNamespace as NS

import pytest
import rfc8785

from aitm_core.documents import canonicalize
from aitm_core.migration.evidence import PATH, reconcile
from aitm_core.models.documents import DocumentSchema


def digest(raw):
    return sha256(raw).hexdigest()


def review(files, number, role):
    folder = f".aitm/stories/000/{number}/{role}"
    path = f"{folder}/original.md"
    bundle = folder + "/portable"
    raw = b"# Reviewed\n"
    files[path] = raw
    identity = dict(story=number, artifact_path=path, level="xpr")
    h = "sha256:" + digest(raw)

    def write(name, fields, body=""):
        files[bundle + "/" + name] = (
            b"---\n"
            + json.dumps(identity | fields).encode()
            + b"\n---\n"
            + body.encode()
        )

    write(
        "review-manifest.md",
        dict(
            schema="aitm.review-manifest/v0",
            authority_assurance="declared-manual",
            session_identity_kind="test",
            rounds=1,
            outcome="exhausted",
            base_digest=h,
            final_digest=h,
        ),
    )
    files[bundle + "/patch-000.diff"] = (
        f"diff --git a/{path} b/{path}\nnew file mode 100644\n--- /dev/null\n+++ b/{path}\n@@ -0,0 +1 @@\n+# Reviewed\n"
    ).encode()
    files[bundle + "/patch-001.diff"] = b""
    for who in ("author", "reviewer"):
        write(
            who + "-response-1.md",
            dict(
                schema="aitm.review-response/v0",
                role=who,
                round=1,
                artifact_digest=h,
                agent=dict(host="cli", model_id="test", effort="high", provider=who),
                **{who + "_session": who},
                **({"patch": "patch-001.diff"} if who == "author" else {}),
            ),
            "## Decision\naccepted\n" if who == "reviewer" else "",
        )
    return dict(
        bundle=bundle,
        artifact=path,
        raw=digest(raw),
        namespace="test",
        author=["author", "author"],
        reviewer=["reviewer", "reviewer"],
    )


@pytest.fixture
def sample():
    files, headers, events = {}, {}, {}

    def row(n, state):
        folder = f".aitm/stories/000/{n}/"
        issue = f"fixture#{n}"
        files[folder + "events.jsonl"] = b"events"
        headers[n] = NS(
            path=folder + "story.md",
            raw_digest="a" * 64,
            fields=dict(id=n, state=state, issue=issue),
        )
        events[n] = [
            NS(event_type="core.story.graduated", data=dict(issue=issue)),
            NS(
                event_type="core.state.entered",
                data=dict(state=state),
                provenance=dict(route="manual-bootstrap", runtime_transition=False),
            ),
        ]
        return dict(story=n, issue=issue, header="a" * 64, events=digest(b"events"))

    target = row(10, "ready")
    estimate = {"agent-hours": 2, "size": "S"}
    headers[10].fields.update(priority="P2", estimate=estimate)
    events[10].insert(1, NS(event_type="core.estimate.set", data=estimate.copy()))
    for role in ("design", "plan"):
        doc = review(files, 10, role)
        raw = (
            b'---\n{"schema":"aitm.doc/v1","story":10,"role":"'
            + role.encode()
            + b'"}\n---\n# Reviewed\n'
        )
        target[role] = doc | dict(
            canonical=canonicalize(raw, DocumentSchema()).canonical_sha256
        )
    delivery = row(9, "closed") | dict(
        result=review(files, 9, "plan"),
        closed=True,
        disposition="delivered",
    )
    delivery["observation"] = digest(
        rfc8785.dumps(
            dict(
                story=9,
                issue="fixture#9",
                closed=True,
                disposition="delivered",
                events=delivery["events"],
                artifact=delivery["result"]["raw"],
            )
        )
    )
    data = dict(
        schema="aitm.migration-evidence/v1",
        planning=target | dict(generation=1),
        deliveries=[delivery],
    )
    policy = NS(design=("xpr",), plan=("xpr",), assurances=("declared-manual",))

    def run(pin=None, assurances=("declared-manual",)):
        policy.assurances = assurances
        files[PATH] = rfc8785.dumps(data)
        d = NS(
            deviations=("evidence-" + digest(files[PATH]),) if pin is None else pin,
            expected_tip="f" * 40,
            declaration_hash="e" * 64,
            configuration=NS(review=NS(documents=policy)),
        )
        return reconcile(d, files, headers, events, {10: [9]})

    return run, data, files, events


def test_exact_selection(sample):
    run, data, files, events = sample
    assert run(()) == {}
    result = run()
    assert set(result) == {9, 10}
    assert result[9].delivery
    assert result[10].estimate.priority == "P2"
    assert [fact.role for fact, raw in result[10].documents] == ["design", "plan"]
    for fact, raw in result[10].documents:
        assert raw.endswith(b"# Reviewed\n") and digest(raw) == fact.raw_digest
        assert fact.policy_digest == "e" * 64 and fact.source_planning_sha == "f" * 40
    with pytest.raises(ValueError):
        run(("evidence-" + "0" * 64,))


@pytest.mark.parametrize(
    "fault",
    [
        "observation",
        "superseded",
        "wrong-story",
        "wrong-issue",
        "missing",
        "duplicate",
        "log",
        "estimate",
        "terminal",
        "foreign",
        "changed",
        "verdict",
        "missing-turn",
        "collision",
        "canonical",
        "identity",
        "not-delivered",
        "not-closed",
        "generation",
    ],
)
def test_requires_matching_evidence(sample, fault):
    run, data, files, events = sample
    p = data["planning"]
    d = data["deliveries"][0]
    doc = p["design"]
    response = doc["bundle"] + "/reviewer-response-1.md"
    match fault:
        case "observation":
            d["observation"] = "a" * 64
        case "superseded":
            events[10].insert(-1, NS(event_type="core.estimate.corrected", data={}))
        case "wrong-story":
            d["story"] = 99
        case "wrong-issue":
            d["issue"] = "other"
        case "missing":
            data["deliveries"] = []
        case "duplicate":
            data["deliveries"].append(d)
        case "log":
            p["events"] = "0" * 64
        case "estimate":
            events[10][1].data["size"] = "L"
        case "terminal":
            events[9][-1].data["state"] = "open"
        case "foreign":
            p["plan"] = d["result"] | dict(canonical=doc["canonical"])
        case "changed":
            files[doc["artifact"]] += b"changed"
        case "verdict":
            files[response] = files[response].replace(
                b"accepted", b"revisions-requested"
            )
        case "missing-turn":
            del files[response]
        case "collision":
            files[".aitm/stories/000/10/design/migrated.md"] = b"taken"
        case "canonical":
            doc["canonical"] = "0" * 64
        case "identity":
            doc["author"] = doc["reviewer"]
        case "not-delivered":
            d["disposition"] = "unverified"
        case "not-closed":
            d["closed"] = False
        case "generation":
            p["generation"] = 2
    with pytest.raises(ValueError):
        run()


def test_policy_assurances_are_alternatives(sample):
    run, *_ = sample
    with pytest.raises(ValueError, match="assurance not permitted"):
        run(assurances=("independently-attested",))
    assert run(assurances=("declared-manual", "independently-attested")) == run()


def test_cutover_story_projection(sample):
    from aitm_core.documents import _parse
    from aitm_core.events import core_reducers, fold
    from aitm_core.migration.apply import SourceContext, _story_files
    from aitm_core.migration.v0 import map_v0
    from aitm_core.models.lifecycle import Relationships
    from aitm_core.models.operations import story_event_path
    from tests.unit.test_c46_mapping import (
        TIMESTAMP,
        header,
        inventory,
        record,
        records,
    )

    run, _, files, events = sample
    credits = run()
    unselected = run(())
    profile = NS(
        id="example",
        source=NS(digest="1" * 64),
        lifecycle=NS(terminal="closed", non_delivery="closed"),
        states=[NS(id=s, label=s) for s in ("ready", "closed")],
    )
    context = SourceContext(profile, files, TIMESTAMP, {}, {})

    def project(n, selected):
        path = story_event_path(n)
        rows = [
            record(n, e.event_type, e.data, provenance=getattr(e, "provenance", {}))
            for e in events[n]
        ]
        if n == 9:
            rows.insert(1, record(n, "core.state.entered", dict(state="ready")))
        source = {
            path: records(*rows),
            path.replace("events.jsonl", "story.md"): header(n, "story"),
        }
        files.update(source)
        i = inventory(source)
        m = map_v0(i)
        out = _story_files(
            i.headers[0],
            m.stories[0],
            m.events,
            Relationships(),
            context,
            "fixture",
            opaque=(),
            aliases=(),
            retained_paths=(),
            credit=selected.get(n),
        )
        life = fold(out[path].splitlines(keepends=True), core_reducers()).domains[
            "lifecycle"
        ]
        return life, out

    original, plain = project(9, unselected)
    assert original.transitions[-1].disposition == "unverified"
    assert project(9, {})[1] == plain
    delivered, _ = project(9, credits)
    assert len(delivered.transitions) == len(original.transitions)
    assert delivered.transitions[-1].mode == "advisory"
    assert delivered.transitions[-1].disposition == "delivered"
    assert not project(10, unselected)[0].accepted_documents
    life, out = project(10, credits)
    assert life.estimates["refine"] == credits[10].estimate
    assert set(life.accepted_documents) == {"design", "plan"}
    for role, fact in life.accepted_documents.items():
        assert fact.path not in files
        assert digest(out[fact.path]) == fact.raw_digest
        assert (
            canonicalize(out[fact.path], DocumentSchema()).canonical_sha256
            == fact.canonical_digest
        )
        assert (
            role + "/migrated.md"
            in _parse(out[".aitm/stories/000/10/story.md"]).header["files"]
        )
    profile.lifecycle.terminal = "other"
    with pytest.raises(ValueError, match="final transition to the configured terminal"):
        project(9, credits)
