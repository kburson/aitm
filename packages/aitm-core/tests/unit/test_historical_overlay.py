"""Isolated historical graph experiment."""

from hashlib import sha256
from types import SimpleNamespace as NS

import pytest
import rfc8785

from aitm_core.migration.history import PATH, Historical, historical_overlay
from aitm_core.relationships import (
    GraphConflict,
    LinkRequest,
    Relationships,
    StoryGraph,
    checked_relations,
    link_changes,
)
from aitm_core.store.validation import _check_tree, _Entry


def fixture():
    files = {"a/story.md": b"done", "a/events.jsonl": b"legacy"}
    kinds = {1: "epic", 2: "spike", 3: "story", 4: "story", 5: "story", 6: "story"}
    links = {
        1: Relationships(children=(2,)),
        2: Relationships(parent=1, blocking=(3,)),
        3: Relationships(blocked_by=(2,)),
        4: Relationships(children=(5,)),
        5: Relationships(parent=4),
        6: Relationships(),
    }
    rows = [
        NS(
            event_type="core." + k,
            provenance={"route": "manual-bootstrap", "runtime_transition": False},
        )
        for k in (
            "epic-supplement.recorded",
            "spike.acceptance.recorded",
            "evidence.recorded",
        )
    ]
    raw = rfc8785.dumps(
        dict(
            records=[
                dict(
                    story=2,
                    kind="spike",
                    links=links[2].model_dump(mode="json"),
                    header=sha256(b"done").hexdigest(),
                    events=sha256(b"legacy").hexdigest(),
                )
            ],
            parents=[[5, 4]],
        )
    )
    pin = "read-only-" + sha256(raw).hexdigest()
    args = dict(
        kinds=kinds,
        links=links,
        terminals={2: ("a/story.md", rows)},
        inputs=files,
        deviations=(pin,),
        approved=pin,
    )
    return args, raw, pin


def test_bind_exact_source_and_pairs():
    args, raw, pin = fixture()
    data = historical_overlay(**args)
    assert data.encoded() == raw
    assert Historical.load(raw, (pin,), pin) == data
    with pytest.raises(ValueError):
        Historical.load(raw + b" ", (pin,), pin)
    with pytest.raises(ValueError):
        Historical.load(raw, (), pin)
    with pytest.raises(ValueError):
        historical_overlay(**dict(args, deviations=("read-only-wrong",)))
    with pytest.raises(ValueError):
        historical_overlay(**dict(args, deviations=()))
    with pytest.raises(ValueError):
        historical_overlay(**dict(args, kinds={**args["kinds"], 4: "epic"}))
    with pytest.raises(ValueError):
        historical_overlay(**dict(args, terminals={}))
    args["inputs"]["a/events.jsonl"] = b"other"
    with pytest.raises(ValueError):
        historical_overlay(**args)


def test_rejects_unproved_or_extra_terminal():
    args, _, _ = fixture()
    args["terminals"][6] = args["terminals"][2]
    with pytest.raises(ValueError):
        historical_overlay(**args)
    del args["terminals"][6]
    args["terminals"][2][1][0].provenance["runtime_transition"] = True
    with pytest.raises(ValueError):
        historical_overlay(**args)


def test_graph_is_read_only_at_historical_boundaries():
    args, _, _ = fixture()
    history = historical_overlay(**args)
    active = {
        n: NS(relationships=rel, kind=args["kinds"][n], transitions=())
        for n, rel in args["links"].items()
        if n != 2
    }
    graph = StoryGraph(active, {}, {}, history)
    checked_relations(graph, {})
    assert link_changes(graph, LinkRequest(story=6, other=3, relation="blocked-by"))
    for changes in (
        {1: Relationships()},
        {3: Relationships()},
        {2: Relationships()},
        {5: Relationships(), 4: Relationships()},
        {4: Relationships(children=(5, 6)), 6: Relationships(parent=4)},
    ):
        with pytest.raises(GraphConflict):
            checked_relations(graph, changes)
    with pytest.raises(GraphConflict):
        checked_relations(graph, {}, (2, "story"))
    with pytest.raises(GraphConflict):
        link_changes(graph, LinkRequest(story=6, other=2, relation="parent"))


def test_protect_archive_number():
    args, raw, pin = fixture()
    data = historical_overlay(**args)
    for path in (
        ".aitm/stories/000/2/events.jsonl",
        ".aitm/stories/000/2/story.md",
        ".aitm/stories/000/2/plan/new.md",
    ):
        with pytest.raises(ValueError):
            data.check_path(path)
    data.check_path(".aitm/stories/000/3/story.md")


def test_reject_direct_historical_append():

    args, raw, pin = fixture()
    repo, files = approved_repo(raw, pin)
    entry = _Entry("100644", "blob", "4" * 40)
    old = dict.fromkeys(files, entry)
    snap = NS(tree="2" * 40)
    with pytest.raises(ValueError, match="immutable historical identity"):
        _check_tree(
            repo,
            None,
            snap,
            snap,
            old,
            {**old, ".aitm/stories/000/2/events.jsonl": entry},
        )


def test_self_approved_new_set_is_rejected():
    args, raw, _ = fixture()
    changed = raw.replace(b"[[5,4]]", b"[]")
    with pytest.raises(ValueError):
        Historical.load(
            changed, ("read-only-" + sha256(changed).hexdigest(),), args["approved"]
        )


def test_extra_valid_delivery_witness_fails_even_with_recomputed_pin():
    import json

    args, raw, pin = fixture()

    rows = [
        NS(
            event_type="core." + k,
            provenance={"route": "manual-bootstrap", "runtime_transition": False},
        )
        for k in ("epic-supplement.recorded", "delivery.recorded", "evidence.recorded")
    ]
    args["terminals"][6] = ("b/story.md", rows)
    args["inputs"].update({"b/story.md": b"done", "b/events.jsonl": b"legacy"})
    altered = json.loads(raw)
    altered["records"].append(
        dict(
            altered["records"][0],
            kind="story",
            story=6,
            links=args["links"][6].model_dump(mode="json"),
        )
    )
    new = "read-only-" + sha256(rfc8785.dumps(altered)).hexdigest()
    args["deviations"] = (new,)
    with pytest.raises(ValueError):
        historical_overlay(**args)
    assert args["approved"] == pin


def test_immutable_control_files_and_unrelated_change():

    _, raw, pin = fixture()

    repo, files = approved_repo(raw, pin)
    old = dict.fromkeys(files, _Entry("100644", "blob", "4" * 40))
    edit = _Entry("100644", "blob", "5" * 40)
    snap = NS(tree="2" * 40)
    for k in files:
        with pytest.raises(ValueError):
            _check_tree(repo, None, snap, snap, old, {**old, k: edit})
        with pytest.raises(ValueError):
            _check_tree(
                repo, None, snap, snap, old, {p: v for p, v in old.items() if p != k}
            )
    _check_tree(
        repo, None, snap, snap, old, {**old, ".aitm/stories/000/3/plan/new.md": edit}
    )
    _check_tree(repo, None, snap, snap, {}, {".aitm/stories/000/2/story.md": edit})
    with pytest.raises(ValueError):
        _check_tree(repo, None, snap, snap, {}, old)


A, C, P, ROOT = (x * 40 for x in "acde")
APPROVAL = "aitm-history-approval.json"


def approved_repo(raw, pin, *, tip=P, root=ROOT):
    from aitm_core.config import CommittedFile
    from aitm_core.store.validation import MIGRATION_RECEIPT_PATH
    from tests.integration.test_c28 import PROFILE as WORKFLOW_BYTES
    from tests.support.c07 import WORKFLOW, settings_at

    uuid = "b19c7c80-64bd-40be-a9d2-b317c949af71"
    base = settings_at(root).replace("fixture-store", uuid)
    config = (
        base
        + f"""
[store.legacy_root]
root_commit = "{root}"
approved_tip = "{tip}"
adapter_version = "aitm-v0/v1"
allowed_deviations = ["{pin}","legacy-actor-unavailable"]
"""
    ).encode()
    policy = CommittedFile("aitm.user.toml", config).digest
    workflow = sha256(WORKFLOW_BYTES).hexdigest()
    approval = rfc8785.dumps(
        dict(
            schema="aitm.history-approval/v1",
            store_uuid=uuid,
            code_repository="fixture-code",
            planning_repository="fixture-records",
            code_ref="refs/heads/trunk",
            planning_ref="refs/heads/records",
            root=root,
            tip=tip,
            adapter="aitm-v0/v1",
            declaration=policy,
            workflow=workflow,
            pin=pin,
        )
    )
    files = {
        PATH: raw,
        MIGRATION_RECEIPT_PATH: rfc8785.dumps(
            dict(
                schema="aitm.migration-receipt/v1",
                deviations=[pin],
                code_revision=C,
                input_tip=tip,
                approved_prefix=tip,
                declaration_hash=policy,
                workflow_digest=workflow,
            )
        ),
    }
    trees = {
        A: {APPROVAL: approval, "aitm.user.toml": base.encode()},
        C: {APPROVAL: approval, "aitm.user.toml": config, WORKFLOW: WORKFLOW_BYTES},
        "2" * 40: files,
    }
    repo = NS(
        trees=trees,
        ref="refs/heads/records",
        commit_header_parents=lambda rev: (A,),
        commit_tree_oid=lambda rev: rev,
        has_regular_blob=lambda t, k: k in trees[t],
        has_tree_entry=lambda t, k: k in trees[t],
        read_blobs=lambda t, ks: {k: trees[t].get(k) for k in ks},
    )
    return repo, files


@pytest.mark.parametrize(
    "change",
    [
        "missing",
        "changed",
        "same",
        "root",
        "tip",
        "policy",
        "workflow",
        "prior-opt-in",
        "code",
        "duplicate",
        "store",
        "ref",
        "malformed",
        "prefix",
        "receipt",
        "self-hash",
    ],
)
def test_retained_approval_is_independent(change):
    import json

    from aitm_core.store.validation import MIGRATION_RECEIPT_PATH, read_history
    from tests.support.c07 import WORKFLOW

    _, raw, pin = fixture()
    repo, files = approved_repo(raw, pin)
    snap = NS(tree="2" * 40)
    assert read_history(repo, snap).pin == pin
    r = json.loads(files[MIGRATION_RECEIPT_PATH])
    if change == "missing":
        del repo.trees[C][APPROVAL]
    if change == "same":
        del repo.trees[A][APPROVAL]
    if change == "changed":
        repo.trees[C][APPROVAL] += b" "
    if change == "root":
        repo.commit_header_parents = lambda rev: ()
    if change == "tip":
        repo.commit_header_parents = lambda rev: (P,)
    if change == "code":
        r["code_revision"] = P
    if change == "policy":
        repo.trees[C]["aitm.user.toml"] += b" "
    if change == "workflow":
        repo.trees[C][WORKFLOW] += b" "
    if change == "prior-opt-in":
        repo.trees[A]["aitm.user.toml"] = repo.trees[C]["aitm.user.toml"]
    if change == "duplicate":
        r["deviations"] *= 2
    if change == "ref":
        repo.ref = "refs/heads/other"
    if change == "prefix":
        r["approved_prefix"] = ROOT
    if change == "receipt":
        del r["workflow_digest"]
    if change == "self-hash":
        files[PATH] = raw.replace(b"[[5,4]]", b"[]")
        r["deviations"] = ["read-only-" + sha256(files[PATH]).hexdigest()]
    if change in ("store", "malformed"):
        blob = (
            repo.trees[A][APPROVAL].replace(b"b19c7c80", b"other")
            if change == "store"
            else b"{}"
        )
        repo.trees[A][APPROVAL] = repo.trees[C][APPROVAL] = blob
    files[MIGRATION_RECEIPT_PATH] = rfc8785.dumps(r)
    with pytest.raises(ValueError):
        read_history(repo, snap)


def test_unapproved_and_unknown_witness_fail():
    args, _, _ = fixture()
    with pytest.raises(ValueError):
        historical_overlay(**dict(args, approved=None))
    args["terminals"][2][1].pop()
    with pytest.raises(ValueError):
        historical_overlay(**args)


def test_historical_links_hold_closeout_without_live_proofs():
    from aitm_core.housekeeping.basis import _dependencies
    from aitm_core.housekeeping.routes import child_records
    from aitm_core.providers.housekeeping import Hold

    args, _, _ = fixture()
    history = historical_overlay(**args)
    graph = StoryGraph(
        {n: NS(relationships=r) for n, r in args["links"].items() if n != 2},
        {},
        {},
        history,
    )
    projection = NS(observe=lambda *_: NS(value=()))
    with pytest.raises(Hold, match="historical"):
        _dependencies(graph, 3, "delivered", projection, NS(repo="repo"))
    with pytest.raises(Hold, match="historical"):
        child_records(graph, (2,), None, None, None)


def test_historical_id_cannot_be_picked_up_or_satisfy_a_dependency():
    from aitm_core.jit import Baseline
    from aitm_core.machine.guards import _dependencies
    from aitm_core.machine.pickup_basis import (
        PickupBasisRequest,
        SourceObservation,
        StandaloneBasis,
        evaluate_pickup_basis,
    )
    from aitm_core.models.attempts import SourceSnapshot
    from aitm_core.store.memory_backend import MemoryBackend

    _, raw, pin = fixture()
    _, files = approved_repo(raw, pin)
    files[".aitm/stories/000/2/evidence/migration/legacy-story.md"] = b"done"
    backend = MemoryBackend(files)
    source = SourceObservation(
        Baseline(kind="deliverable", snapshot=SourceSnapshot(commit=C, tree=A))
    )
    policy = "a" * 64
    result = evaluate_pickup_basis(
        backend,
        backend.snapshot(),
        PickupBasisRequest(2, policy, StandaloneBasis(policy, source)),
    )
    assert (result.status, result.reason) == (
        "unavailable",
        "story history is unavailable",
    )
    guard = _dependencies(
        NS(story=NS(relationships=Relationships(blocked_by=(2,))), blobs=files)
    )
    assert guard.status == "unavailable" and guard.code == "dependency-evidence-missing"


def test_historical_signoff_refuses_before_writing(monkeypatch):
    from contextlib import nullcontext

    from aitm_core.models.common import LocalOutcome
    from aitm_core.reviews import activation
    from aitm_core.signoff import signoff

    _, raw, pin = fixture()
    repo, files = approved_repo(raw, pin)
    files[".aitm/stories/000/2/evidence/migration/legacy-story.md"] = b"done"
    stage = NS(
        outcome=LocalOutcome.COMPLETED,
        policy=object(),
        views=NS(planning=NS(observed_commit="2" * 40)),
    )
    monkeypatch.setattr(activation, "preflight_policy", lambda *a, **kw: stage)
    monkeypatch.setattr(
        activation, "backend", lambda *_: NS(read_tree=lambda x: NS(tree=x))
    )
    workspace = NS(
        lock=nullcontext,
        repo=repo,
        installation=NS(store=NS(planning_remote=None)),
        require=lambda *_: NS(purpose=activation.BindingPurpose.IMPLEMENTATION),
    )
    auth = activation.ReviewAuthority(workspace, 2, "bound", 1, "author")
    with pytest.raises(activation.ReviewUnavailable, match="Story event history"):
        signoff(auth, NS(story=2, by=NS(session="author")))


def test_cutover_reserves_approved_terminal_without_a_live_stream():
    from aitm_core.migration.apply import (
        _read_declaration,
        _source_context,
        build_cutover,
    )
    from aitm_core.relationships import read_graph
    from aitm_core.store.validation import _entries
    from tests.support.c07 import DEFAULT

    from .test_c46_mapping import TIP, TREE, header, inventory, record, records

    folder = ".aitm/stories/000/2/"
    old = header(2, "story").replace(b"id:", b"state: done\nid:")
    events = records(
        *(
            record(
                2,
                "core." + kind,
                {},
                provenance={"route": "manual-bootstrap", "runtime_transition": False},
            )
            for kind in (
                "epic-supplement.recorded",
                "delivery.recorded",
                "evidence.recorded",
            )
        )
    )
    inputs = {folder + "story.md": old, folder + "events.jsonl": events}
    inv = inventory(inputs)
    raw = rfc8785.dumps(
        dict(
            records=[
                dict(
                    story=2,
                    kind="story",
                    links=Relationships().model_dump(mode="json"),
                    header=sha256(old).hexdigest(),
                    events=sha256(events).hexdigest(),
                )
            ],
            parents=[],
        )
    )
    pin = "read-only-" + sha256(raw).hexdigest()
    repo, _ = approved_repo(raw, pin, tip=TIP, root=TIP)
    repo.trees[TREE] = inputs
    repo.read_tree_entries = lambda t: b"".join(
        f"100644 blob {'5' * 40}\t{k}\0".encode() for k in repo.trees[t]
    )
    repo.read_commit_object = lambda _: (
        b"committer fixture <fixture@example.invalid> 1770000000 +0000\n\nfixture"
    )
    declaration = _read_declaration(repo, inv, C)
    context = _source_context(repo, inv, declaration, DEFAULT)
    result = build_cutover(inv, declaration, context)
    assert result.files[PATH] == raw
    assert result.files[folder + "evidence/migration/legacy-story.md"] == old
    assert folder + "events.jsonl" not in result.files
    assert result.receipt.input_tip == result.receipt.approved_prefix == TIP
    assert result.receipt.code_revision == C
    repo.trees["8" * 40] = result.files
    snap = NS(tree="8" * 40)
    _check_tree(
        repo,
        NS(store_uuid=declaration.store_uuid),
        NS(tree=TREE),
        snap,
        {},
        _entries(repo, snap),
        cutover=True,
    )
    graph = read_graph(repo, snap)
    assert 2 not in graph.stories and graph.history.records[0].story == 2


def test_hosted_history_uses_only_installed_cache_and_original_branch(monkeypatch):
    import json

    from aitm_core.migration.history import verify_approval
    from aitm_core.store.validation import MIGRATION_RECEIPT_PATH

    _, raw, pin = fixture()
    repo, files = approved_repo(raw, pin)
    r = json.loads(files[MIGRATION_RECEIPT_PATH])
    cache = "refs/aitm/policy/" + "a" * 64 + "/validated"
    installed = NS(validated_code_ref=cache, code_remote_ref="refs/heads/trunk")
    monkeypatch.setattr(
        "aitm_core.migration.prepare.adoption_installation", lambda _: installed
    )

    def check(ref):
        return verify_approval(
            repo,
            C,
            r["input_tip"],
            r["declaration_hash"],
            r["workflow_digest"],
            r["deviations"],
            ref,
        )

    assert check(cache) == pin
    with pytest.raises(ValueError, match="scope mismatch"):
        check(cache + "-other")
    installed.code_remote_ref = "refs/heads/other"
    with pytest.raises(ValueError, match="scope mismatch"):
        check(cache)
