import json
from dataclasses import replace
from hashlib import sha1, sha256
from pathlib import Path

import pytest
from test_tia_inventory import _CAPABILITIES, _RUNNER, _SKIP_REASON
from tia.inventory import SuitePolicy, classify
from tia.python_graph import ProviderPolicy, PytestScope, UnresolvedScope
from tia.selection import (
    CollectionIdentity,
    InventoryExpectation,
    InventoryPair,
    SelectionPolicy,
    select,
)
from tia.snapshot import (
    Change,
    Entry,
    GitEndpoint,
    GitProfile,
    HostedBinding,
    HostedProvenance,
    HostedRequest,
    LocalObservation,
    LocalProvenance,
    LocalRequest,
    ProbeRequest,
    Snapshot,
    WorktreeEndpoint,
    _canonical,
    resolve,
)
from tia_git_fixture import TiaRepository, guard_processes

_CI = Path(__file__).resolve().parents[1]
_SUITES = (_CI / "tia/suites.json").read_bytes()
_EDGES = (_CI / "tia/edges.json").read_bytes()
_CI103 = (_CI / "policy.json").read_bytes()
_PRODUCT = "packages/aitm-usage/tests/"
_CLI = "tools/ci/tests/test_cli_evidence.py::test_usage_console_help"
_OPTIONAL = (
    _PRODUCT + "test_install.py::test_backup_refuses_store_through_physical_path_alias"
)
_REMOVABLE = (
    _PRODUCT + "test_install.py::test_restore_fences_publication_until_atomic_swap"
)
_TARGET = _PRODUCT + "test_accounting.py"
_NODE = _TARGET + "::test_use[one]"
_REPO = "example/selector"
_GRAPH = ProviderPolicy(
    (b"src", b"packages/aitm-usage", b"tools/ci"),
    (),
    (
        PytestScope(
            "product",
            (),
            (_PRODUCT.rstrip("/").encode(),),
            _PRODUCT.rstrip("/").encode(),
            (),
        ),
        PytestScope("helpers", (), (b"tools/ci/tests",), b"tools/ci/tests", ()),
    ),
    (),
    (),
    (),
)
_EMPTY = b'{"schema":"aitm.tia-edges/v1","edges":[],"path_rules":[]}'


def _encode(value):
    return json.dumps(
        value, sort_keys=True, ensure_ascii=False, separators=(",", ":")
    ).encode("utf-8")


def _write(repo, name, data):
    path = repo.root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


@pytest.fixture
def files():
    policy = json.loads(_CI103)
    product = [*policy["required_tests"], _CLI, _OPTIONAL, _NODE]
    helpers = json.loads(_SUITES)["profiles"]["ci-helpers"]["targets"]
    return dict.fromkeys([*(node.split("::", 1)[0] for node in product), *helpers], b"")


@pytest.fixture
def repo(tmp_path, monkeypatch, request, files):
    request.addfinalizer(guard_processes())
    repository = TiaRepository(tmp_path, monkeypatch)
    for path, contents in files.items():
        _write(repository, path, contents)
    return repository


def _git_blob_id(data):
    return sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def _selection_snapshots(baseline, candidate, role="local-effective"):
    """Provide the selector with captured endpoints and an in-memory content port."""
    local = role == "local-effective"
    old_bytes = {path.encode(): data for path, data in baseline.items()}
    new_bytes = {path.encode(): data for path, data in candidate.items()}
    old = {
        path: Entry(path, "100644", _git_blob_id(data))
        for path, data in sorted(old_bytes.items())
    }
    new = {
        path: Entry(
            path, "100644", sha256(data).hexdigest() if local else _git_blob_id(data)
        )
        for path, data in sorted(new_bytes.items())
    }
    changes = []
    for path in sorted(old.keys() | new.keys()):
        if path not in old:
            changes.append(Change("A", None, new[path]))
        elif path not in new:
            changes.append(Change("D", old[path], None))
        elif old_bytes[path] != new_bytes[path]:
            changes.append(Change("M", old[path], new[path]))
    changes = tuple(changes)
    base = GitEndpoint("1" * 40, "2" * 40)
    git = GitProfile("2.50.0", "sha1")
    if local:
        observation = LocalObservation(
            base,
            b"refs/heads/trunk",
            tuple(old.values()),
            tuple(sorted(new.keys() - old.keys())),
            (),
            (),
            (),
            tuple(new.values()),
            (),
        )
        endpoint = WorktreeEndpoint(
            sha256(_canonical({"version": 1, "observation": observation})).hexdigest()
        )
        provenance = LocalProvenance(git, observation, (), (), changes)
    else:
        endpoint = GitEndpoint("3" * 40, "4" * 40)
        is_pr = role == "pr-tested"
        binding = HostedBinding(
            _REPO,
            "refs/pull/142/merge" if is_pr else "refs/heads/trunk",
            102,
            3,
            base.commit,
            endpoint.commit,
            endpoint.tree,
            "5" * 40 if is_pr else None,
        )
        provenance = HostedProvenance(binding, git)
    mode = "local" if local else "hosted"
    return (
        Snapshot(
            _REPO,
            mode,
            "baseline",
            base,
            base,
            tuple(old.values()),
            changes,
            provenance,
            lambda entry: old_bytes[entry.path],
        ),
        Snapshot(
            _REPO,
            mode,
            role,
            endpoint,
            base,
            tuple(new.values()),
            changes,
            provenance,
            lambda entry: new_bytes[entry.path],
        ),
    )


def _snapshots(repo, base, role="local-effective"):
    if role == "local-effective":
        return resolve(repo.root, LocalRequest(_REPO, role, base))
    head = repo.commit()
    tree = repo.tree(head)
    if role == "pr-tested":
        tested = repo.commit_tree(tree, (base, head), "PR")
        ref = "refs/pull/142/merge"
    else:
        tested, head, ref = head, None, "refs/heads/trunk"
    binding = HostedBinding(_REPO, ref, 102, 3, base, tested, tree, head)
    return resolve(
        repo.root,
        HostedRequest(_REPO, role, ref, 102, 3, base, tested, tree, head, binding),
    )


def _collection_for(snapshot):
    if snapshot.mode == "local":
        return None
    endpoint = snapshot.endpoint_identity
    if snapshot.ref_role == "baseline":
        return CollectionIdentity(
            _REPO, endpoint.commit, endpoint.tree, "refs/heads/trunk", 77, 1
        )
    binding = snapshot.provenance.binding
    return CollectionIdentity(
        _REPO,
        endpoint.commit,
        endpoint.tree,
        binding.ref,
        binding.run_id,
        binding.run_attempt,
    )


def _inventory(
    snapshot, *, suite=_SUITES, ci103=_CI103, extra=(_NODE, _OPTIONAL), skip=False
):
    collection = _collection_for(snapshot)
    if collection is None:
        binding = {
            "kind": "local_advisory",
            "repository": _REPO,
            "snapshot": {"content_digest": snapshot.digest},
        }
    else:
        binding = {
            "kind": "hosted_collection_proof",
            "repository": collection.repository,
            "snapshot": {
                "commit": collection.commit,
                "tree": collection.tree,
                "ref": collection.ref,
                "run_id": collection.run_id,
                "run_attempt": collection.run_attempt,
            },
        }

    def lane(profile, items):
        return {
            "profile": profile,
            "platform_scope": "portable",
            "binding": binding,
            "runner": _RUNNER.copy(),
            "capabilities": list(_CAPABILITIES),
            "observer": "2" * 64,
            "controls": {"workflow": "3" * 40},
            "receipt_sha256": "5" * 64,
            "exit_code": 0,
            "complete": True,
            "deselected": [],
            "items": items,
        }

    policy = json.loads(ci103)
    helpers = json.loads(suite)["profiles"]["ci-helpers"]["targets"]
    items = [
        {"nodeid": node, "disposition": "collected"}
        for node in [*policy["required_tests"], _CLI, *extra]
    ]
    if skip:
        for item in items:
            if item["nodeid"] == _OPTIONAL:
                item.update(
                    disposition="allowed_skip",
                    reason=policy["optional_skips"][_OPTIONAL],
                )
    source = _encode(
        {
            "schema": "aitm.tia-collection/v1",
            "binding": binding,
            "scopes": [
                lane("product-cli", items),
                lane(
                    "ci-helpers",
                    [
                        {"nodeid": path + "::test_fixture", "disposition": "collected"}
                        for path in helpers
                    ],
                ),
            ],
        }
    )
    collection_doc = json.loads(source)
    if "second-portable" in json.loads(suite)["runners"]:
        second = lane("product-cli", items)
        second["platform_scope"] = second["runner"]["profile"] = "second-portable"
        collection_doc["scopes"].append(second)
    rules = SuitePolicy(suite, ci103, "full")
    raw = classify(_encode(collection_doc), rules)
    expected = InventoryExpectation(
        sha256(raw).hexdigest(),
        rules,
        tuple(map(_encode, json.loads(raw)["scopes"])),
        collection,
    )
    return raw, expected


def _inputs(before, after, *, ci103=_CI103, **kwargs):
    old, old_expected = _inventory(before, ci103=ci103)
    new, new_expected = _inventory(after, ci103=ci103, **kwargs)
    return InventoryPair(old, new), SelectionPolicy(
        old_expected, new_expected, _GRAPH, _EMPTY
    )


def _key(node, owner="aitm-usage"):
    return ("pytest", owner, "portable", node)


def _reencode_candidate(pair, policy, mutation):
    document = json.loads(pair.after)
    mutation(document)
    raw = _encode(document)
    return replace(pair, after=raw), replace(
        policy, after=replace(policy.after, inventory_sha256=sha256(raw).hexdigest())
    )


@pytest.mark.parametrize("role", ["local-effective", "pr-tested", "trunk-tested"])
def test_binds_independent_endpoint_inventories(files, role):
    baseline = files.copy()
    files[_TARGET] = b"VALUE = 1\n"
    before, after = _selection_snapshots(baseline, files, role)
    pair, policy = _inputs(before, after)
    result = select(before, after, pair, policy)
    assert result.mode == "selected"
    assert _key(_NODE) in result.selected
    assert result.provenance == (
        "local_advisory" if role == "local-effective" else "hosted"
    )
    assert result.before.snapshot_sha256 == before.digest
    assert result.after.snapshot_sha256 == after.digest
    assert result.before.inventory_sha256 == sha256(pair.before).hexdigest()
    assert result.after.inventory_sha256 == sha256(pair.after).hexdigest()


@pytest.mark.parametrize(
    "field,value",
    [
        ("ref", "refs/pull/143/merge"),
        ("run_id", 111),
        ("run_attempt", 4),
    ],
)
def test_stale_hosted_collection_expectation_is_unavailable(files, field, value):
    baseline = files.copy()
    files[_TARGET] = b"VALUE = 1\n"
    before, after = _selection_snapshots(baseline, files, "pr-tested")
    pair, policy = _inputs(before, after)
    stale = replace(policy.after.collection, **{field: value})
    result = select(
        before,
        after,
        pair,
        replace(policy, after=replace(policy.after, collection=stale)),
    )
    assert result.mode == "unavailable"
    assert result.selected == ()
    assert "candidate-inventory" in result.reasons[0]


def test_bad_before_expectation_runs_every_candidate_lane(files):
    baseline = files.copy()
    before, after = _selection_snapshots(baseline, files)
    pair, policy = _inputs(before, after)
    result = select(
        before,
        after,
        pair,
        replace(policy, before=replace(policy.before, inventory_sha256="0" * 64)),
    )
    assert result.mode == "full"
    assert _key(_NODE) in result.selected
    assert (
        _key("tools/ci/tests/test_file_checks.py::test_fixture", "ci-tools")
        in result.selected
    )
    assert len(result.selected) == len(json.loads(pair.after)["obligations"])


@pytest.mark.parametrize(
    "fault", ["digest", "canonical", "lane", "policy", "mandatory", "row"]
)
def test_candidate_inventory_must_be_complete_and_exact(files, fault):
    baseline = files.copy()
    before, after = _selection_snapshots(baseline, files)
    pair, policy = _inputs(before, after)
    if fault == "digest":
        pair = replace(pair, after=pair.after + b"\n")
    elif fault == "canonical":
        raw = pair.after + b"\n"
        pair = replace(pair, after=raw)
        policy = replace(
            policy,
            after=replace(policy.after, inventory_sha256=sha256(raw).hexdigest()),
        )
    elif fault == "lane":
        pair, policy = _reencode_candidate(
            pair, policy, lambda doc: doc["scopes"][0]["runner"].update(name="other")
        )
    elif fault == "policy":
        pair, policy = _reencode_candidate(
            pair, policy, lambda doc: doc.update(ci103_policy_sha256="9" * 64)
        )
    elif fault == "mandatory":
        pair, policy = _reencode_candidate(
            pair,
            policy,
            lambda doc: doc["obligations"].remove(
                next(row for row in doc["obligations"] if row["nodeid"] == _REMOVABLE)
            ),
        )
    else:
        pair, policy = _reencode_candidate(
            pair, policy, lambda doc: doc["obligations"].reverse()
        )
    result = select(before, after, pair, policy)
    assert result.mode == "unavailable"
    assert result.selected == ()
    assert result.reasons
    if fault == "mandatory":
        assert "missing mandatory" in " ".join(result.reasons)
        assert result.missing_required == (_key(_REMOVABLE),)


def _manifest(*, edges=(), rules=()):
    return _encode(
        {"schema": "aitm.tia-edges/v1", "edges": list(edges), "path_rules": list(rules)}
    )


def _edge(rule, consumer, dependency, kind="runtime-file"):
    return {
        "id": rule,
        "consumer": consumer,
        "input": dependency,
        "kind": kind,
        "rationale": "fixture dependency",
    }


def _rule(rule, path, kind="non-test"):
    return {"id": rule, "path": path, "kind": kind, "rationale": "fixture rule"}


def _provider(*, incomplete=()):
    return replace(_GRAPH, incomplete_inputs=incomplete)


def _witnesses(result, path, key=_key(_NODE)):
    return {
        item.side: item
        for item in result.witnesses
        if item.path == path and item.key == key
    }


def test_renamed_module_selects_former_consumer(repo):
    _write(repo, "src/old.py", b"VALUE = 1\n")
    _write(repo, _TARGET, b"import old\n")
    base = repo.commit()
    repo.rename("src/old.py", "src/new.py")
    _write(repo, _TARGET, b"import new\n")
    before, after = _snapshots(repo, base)
    (staged,) = after.provenance.staged_changes
    assert (staged.status, staged.old.path, staged.new.path) == (
        "R",
        b"src/old.py",
        b"src/new.py",
    )
    assert staged.old.content_id == staged.new.content_id
    pair, policy = _inputs(before, after)
    result = select(before, after, pair, replace(policy, provider=_provider()))
    assert result.mode == "selected"
    former = _witnesses(result, b"src/old.py")
    assert set(former) == {"before"}
    assert [(hop.input, hop.consumer, hop.kind) for hop in former["before"].hops] == [
        (b"src/old.py", _TARGET.encode(), "import"),
    ]
    assert set(_witnesses(result, b"src/new.py")) == {"after"}
    assert {
        side: w.hops for side, w in _witnesses(result, _TARGET.encode()).items()
    } == {
        "before": (),
        "after": (),
    }


def test_direct_and_multihop_exact_witnesses(files):
    files["src/leaf.py"] = b"import a\n"
    files["src/a.py"] = b"import leaf\n"
    files["src/b.py"] = b"import leaf\n"
    files[_PRODUCT + "conftest.py"] = b"import b\n"
    files[_TARGET] = b"import a\nimport b\n"
    fixture_test = _PRODUCT + "test_claude.py"
    fixture_key = _key(fixture_test + "::test_fixture[two]")
    files[fixture_test] = b""
    baseline = files.copy()
    files["src/leaf.py"] = b"import a\nVALUE = 2\n"
    before, after = _selection_snapshots(baseline, files)
    old, old_expected = _inventory(before, extra=(_NODE, fixture_key[3]))
    new, new_expected = _inventory(after, extra=(_NODE, fixture_key[3]))
    pair = InventoryPair(old, new)
    policy = SelectionPolicy(old_expected, new_expected, _GRAPH, _EMPTY)
    result = select(before, after, pair, policy)
    assert result.mode == "selected"
    target = _witnesses(result, b"src/leaf.py")
    assert set(target) == {"before", "after"}
    assert target["before"].hops == target["after"].hops
    assert [edge.consumer for edge in target["after"].hops] == [
        b"src/a.py",
        _TARGET.encode(),
    ]
    fixture = _witnesses(result, b"src/leaf.py", fixture_key)
    assert [edge.kind for edge in fixture["after"].hops] == [
        "import",
        "import",
        "pytest-fixture",
    ]
    assert [edge.consumer for edge in fixture["after"].hops] == [
        b"src/b.py",
        (_PRODUCT + "conftest.py").encode(),
        fixture_test.encode(),
    ]
    assert fixture["after"].hops[-1].rules == ("pytest:product",)


def test_cross_package_declared_subprocess_path(files):
    cli = "packages/aitm-usage/src/aitm_usage/cli.py"
    files[cli] = b"VALUE = 1\n"
    baseline = files.copy()
    files[cli] = b"VALUE = 2\n"
    before, after = _selection_snapshots(baseline, files)
    pair, policy = _inputs(before, after)
    manifest = _EDGES
    result = select(before, after, pair, replace(policy, manifest=manifest))
    assert result.mode == "selected"
    witnesses = _witnesses(result, cli.encode(), _key(_CLI))
    assert set(witnesses) == {"before", "after"}
    for witness in witnesses.values():
        (hop,) = witness.hops
        assert (hop.kind, hop.input, hop.consumer, hop.rules) == (
            "subprocess",
            cli.encode(),
            _CLI.split("::")[0].encode(),
            ("cli-help-subprocess",),
        )
    assert result.manifest_sha256 == sha256(manifest).hexdigest()
    assert result.provider_policy_sha256


def test_deleted_source_keeps_only_surviving_former_witnesses(files):
    other = _TARGET + "::test_use[two]"
    files["src/retired.py"] = b"VALUE = 1\n"
    files[_TARGET] = b"import retired\n"
    baseline = files.copy()
    del files["src/retired.py"]
    files[_TARGET] = b"VALUE = 1\n"
    before, after = _selection_snapshots(baseline, files)
    old, old_expected = _inventory(before, extra=(_NODE, other))
    new, new_expected = _inventory(after, extra=(_NODE,))
    result = select(
        before,
        after,
        InventoryPair(old, new),
        SelectionPolicy(old_expected, new_expected, _provider(), _EMPTY),
    )
    assert set(_witnesses(result, b"src/retired.py")) == {"before"}
    assert not _witnesses(result, b"src/retired.py", _key(other))
    assert result.removed == (_key(other),)
    assert result.mode == "full"


def test_known_edge_plus_unbounded_reader_runs_full(files):
    files["src/leaf.py"] = b"VALUE = 1\n"
    files[_TARGET] = b"import leaf\n"
    baseline = files.copy()
    files["src/leaf.py"] = b"VALUE = 2\n"
    before, after = _selection_snapshots(baseline, files)
    suite = json.loads(_SUITES)
    suite["runners"]["second-portable"] = {
        **suite["runners"]["portable"],
        "platform_scope": "second-portable",
    }
    suite["workloads"]["full"]["required_pairs"].append(
        ["product-cli", "second-portable"]
    )
    raw_suite = _encode(suite)
    old, old_expected = _inventory(before, suite=raw_suite)
    new, new_expected = _inventory(after, suite=raw_suite)
    provider = _provider(
        incomplete=(
            UnresolvedScope(b"src/reader.py", "runtime-reader", "unknown", None),
        )
    )
    result = select(
        before,
        after,
        InventoryPair(old, new),
        SelectionPolicy(old_expected, new_expected, provider, _EMPTY),
    )
    assert result.mode == "full"
    assert _key(_NODE) in result.selected
    assert ("pytest", "aitm-usage", "second-portable", _NODE) in result.selected
    assert (
        _key("tools/ci/tests/test_verify_pr.py::test_fixture", "ci-tools")
        in result.selected
    )
    assert len(result.selected) == len(json.loads(new)["obligations"])
    assert set(_witnesses(result, b"src/leaf.py")) == {"before", "after"}
    assert {r.code for r in result.paths[0].uncertainties} == {"runtime-reader"}


@pytest.mark.parametrize(
    "bound,mode", [(b"src/transit.py", "full"), (b"src/transit", "selected")]
)
def test_bounded_reader_matches_a_transitive_consumer_by_path_components(
    files, bound, mode
):
    files["src/leaf.py"] = b"VALUE = 1\n"
    files["src/transit.py"] = b"import leaf\n"
    files[_TARGET] = b"import transit\n"
    baseline = files.copy()
    files["src/leaf.py"] = b"VALUE = 2\n"
    before, after = _selection_snapshots(baseline, files)
    pair, policy = _inputs(before, after)
    provider = _provider(
        incomplete=(
            UnresolvedScope(b"src/reader.py", "bounded-reader", "unknown", (bound,)),
        )
    )
    result = select(before, after, pair, replace(policy, provider=provider))
    assert result.mode == mode
    assert bool(result.paths[0].uncertainties) == (mode == "full")
    assert _witnesses(result, b"src/leaf.py")


@pytest.mark.parametrize(
    "endpoint,mode", [("src/transit.py", "full"), ("other/file.py", "selected")]
)
def test_missing_declaration_only_matters_when_an_endpoint_is_reached(
    files, endpoint, mode
):
    files["src/leaf.py"] = b"VALUE = 1\n"
    files["src/transit.py"] = b"import leaf\n"
    files[_TARGET] = b"import transit\n"
    baseline = files.copy()
    files["src/leaf.py"] = b"VALUE = 2\n"
    before, after = _selection_snapshots(baseline, files)
    pair, policy = _inputs(before, after)
    manifest = _manifest(edges=[_edge("missing-runtime", endpoint, "absent/data.json")])
    result = select(
        before, after, pair, replace(policy, manifest=manifest, provider=_provider())
    )
    assert result.mode == mode
    assert _witnesses(result, b"src/leaf.py")
    assert {r.rule for r in result.paths[0].uncertainties} == (
        {"missing-runtime"} if mode == "full" else set()
    )


def test_changed_test_and_non_test_disposition(files):
    files["guide.md"] = b"old"
    baseline = files.copy()
    files["guide.md"] = b"new"
    before, after = _selection_snapshots(baseline, files)
    pair, policy = _inputs(
        before, after, extra=(_NODE, _OPTIONAL, _TARGET + "::test_new")
    )
    manifest = _manifest(rules=[_rule("docs", "guide.md")])
    result = select(before, after, pair, replace(policy, manifest=manifest))
    assert result.mode == "selected"
    assert result.paths[0].disposition == "non-test"
    assert result.paths[0].rules == ("docs",)
    assert _key(_NODE) not in result.selected
    assert _key(_CLI) in result.selected
    assert _key(_TARGET + "::test_new") in result.selected
    assert {(r.key, r.code) for r in result.obligation_reasons} >= {
        (_key(_CLI), "mandatory"),
        (_key(_TARGET + "::test_new"), "newly-collected"),
    }


@pytest.mark.parametrize(
    "kind", ["unclassified", "shared-input", "conflicting-non-test"]
)
def test_unsupported_no_impact_claims_run_full(files, kind):
    dependency = "src/test_accounting.py"
    files[dependency] = b"VALUE = 1\n"
    if kind == "conflicting-non-test":
        files[_TARGET] = b"import test_accounting\n"
    baseline = files.copy()
    files[dependency] = b"VALUE = 2\n"
    before, after = _selection_snapshots(baseline, files)
    pair, policy = _inputs(before, after)
    rule_kind = "non-test" if kind == "conflicting-non-test" else kind
    rules = (
        [] if kind == "unclassified" else [_rule("sample-rule", dependency, rule_kind)]
    )
    result = select(
        before,
        after,
        pair,
        replace(policy, provider=_GRAPH, manifest=_manifest(rules=rules)),
    )
    if kind == "conflicting-non-test":
        assert result.paths[0].disposition != "non-test"
    else:
        assert result.mode == "full"
        assert not _witnesses(result, dependency.encode())
        assert result.paths[0].disposition == "uncertain"


def test_no_tests_requires_positive_classification():
    from tia.selection import PathDisposition, _mode

    known = PathDisposition(b"guide.md", ("after",), "non-test", ("docs",))
    assert _mode((), (known,), ()) == "no-tests"
    assert _mode((), (), ()) == "full"
    assert _mode((), (replace(known, disposition="uncertain"),), ()) == "full"
    assert _mode((_key(_CLI),), (known,), ()) == "selected"


@pytest.mark.parametrize("changed_policy", [False, True])
def test_required_row_removal_retains_verified_deleted_source(files, changed_policy):
    removed_source = _PRODUCT + "test_service_process.py"
    removed = removed_source + "::test_real_service_crash_enrollment_and_private_state"
    baseline = files.copy()
    del files[removed_source]
    before, after = _selection_snapshots(baseline, files)
    pair, policy = _inputs(before, after)
    if changed_policy:
        reviewed = json.loads(_CI103)
        reviewed["required_tests"].remove(removed)
        raw, expected = _inventory(after, ci103=_encode(reviewed))
        pair = replace(pair, after=raw)
        policy = replace(policy, after=expected)
    else:
        pair, policy = _reencode_candidate(
            pair,
            policy,
            lambda doc: doc["obligations"].remove(
                next(row for row in doc["obligations"] if row["nodeid"] == removed)
            ),
        )
    result = select(before, after, pair, policy)
    assert result.removed == (_key(removed),)
    assert result.mode == ("full" if changed_policy else "unavailable")
    assert bool(result.selected) == changed_policy
    assert any(
        ("policy-changed" if changed_policy else "missing mandatory") in r
        for r in result.reasons
    )


def test_allowed_skip_is_kept_and_same_key_disposition_change_runs_full(files):
    files[_PRODUCT + "test_install.py"] = b"VALUE = 1\n"
    baseline = files.copy()
    files[_PRODUCT + "test_install.py"] = b"VALUE = 2\n"
    before, after = _selection_snapshots(baseline, files)
    ci103 = json.loads(_CI103)
    ci103["optional_skips"] = {_OPTIONAL: _SKIP_REASON}
    pair, policy = _inputs(before, after, ci103=_encode(ci103), skip=True)
    result = select(before, after, pair, policy)
    assert result.mode == "full"
    assert result.changed_obligations == (_key(_OPTIONAL),)
    assert result.removed == ()
    assert _key(_OPTIONAL) in result.selected
    assert set(
        _witnesses(result, (_PRODUCT + "test_install.py").encode(), _key(_OPTIONAL))
    ) == {
        "before",
        "after",
    }


def test_declared_fixture_cross_package(files):
    dependency = "runtime/fixture.json"
    fixture = _PRODUCT + "conftest.py"
    files[dependency] = b"{}"
    files[fixture] = b""
    baseline = files.copy()
    files[dependency] = b'{"changed":true}'
    before, after = _selection_snapshots(baseline, files)
    pair, policy = _inputs(before, after)
    manifest = _manifest(
        edges=[_edge("runtime-fixture", fixture, dependency, "fixture")]
    )
    result = select(before, after, pair, replace(policy, manifest=manifest))
    assert result.mode == "selected"
    trace = _witnesses(result, dependency.encode())["after"]
    assert [(hop.kind, hop.consumer, hop.rules) for hop in trace.hops] == [
        ("fixture", fixture.encode(), ("runtime-fixture",)),
        ("pytest-fixture", _TARGET.encode(), ("pytest:product",)),
    ]


@pytest.mark.parametrize(
    "fault", ["duplicate-change", "missing-change", "different-changes"]
)
def test_contradictory_pair_cannot_supply_before_witnesses(files, fault):
    files["src/leaf.py"] = b"VALUE = 1\n"
    files[_TARGET] = b"import leaf\n"
    baseline = files.copy()
    files["src/leaf.py"] = b"VALUE = 2\n"
    before, after = _selection_snapshots(baseline, files)
    if fault == "duplicate-change":
        before = replace(before, changes=before.changes * 2)
        after = replace(after, changes=after.changes * 2)
    elif fault == "missing-change":
        before, after = replace(before, changes=()), replace(after, changes=())
    else:
        before = replace(before, changes=())
    pair, policy = _inputs(before, after)
    result = select(before, after, pair, policy)
    assert result.mode == "full"
    assert not result.witnesses
    assert any(r.startswith("snapshot-pair:") for r in result.reasons)


def test_raw_hosted_path_never_matches_a_display_spelling(repo):
    base = repo.commit()
    path = b"guide-\xff.md"
    repo.add_blob(path, b"new")
    tree = repo.write_tree()
    head = repo.commit_tree(tree, (base,), "raw path")
    ref = "refs/heads/trunk"
    binding = HostedBinding(_REPO, ref, 102, 3, base, head, tree)
    before, after = resolve(
        repo.root,
        HostedRequest(
            _REPO, "trunk-tested", ref, 102, 3, base, head, tree, None, binding
        ),
    )
    pair, policy = _inputs(before, after)
    manifest = _manifest(rules=[_rule("display-lookalike", "guide-\ufffd.md")])
    result = select(before, after, pair, replace(policy, manifest=manifest))
    assert result.mode == "full"
    assert [item.path for item in result.paths] == [path]
    assert not result.paths[0].rules


@pytest.mark.parametrize(
    "manifest",
    [
        _manifest(edges=[_edge("one", _TARGET, "src/../leaf.py")]),
        _manifest(edges=[_edge("one", _TARGET, "src/*.py")]),
        _manifest(rules=[_rule("same", "src/leaf.py"), _rule("same", "other.md")]),
        _manifest(
            rules=[
                _rule("one", "src/leaf.py"),
                _rule("two", "src/leaf.py", "shared-input"),
            ]
        ),
        b'{"schema":"aitm.tia-edges/v1","edges":[],"edges":[],"path_rules":[]}',
    ],
)
def test_invalid_manifest_cannot_narrow_selection(files, manifest):
    files["src/leaf.py"] = b"VALUE = 1\n"
    files[_TARGET] = b"import leaf\n"
    baseline = files.copy()
    files["src/leaf.py"] = b"VALUE = 2\n"
    before, after = _selection_snapshots(baseline, files)
    pair, policy = _inputs(before, after)
    result = select(before, after, pair, replace(policy, manifest=manifest))
    assert result.mode == "full"
    assert _witnesses(result, b"src/leaf.py")
    assert any(r.startswith("declaration-manifest:") for r in result.reasons)


def test_inventory_test_outside_all_qualified_pytest_scopes_forces_full(files):
    files["src/leaf.py"] = b"VALUE = 1\n"
    files[_TARGET] = b"import leaf\n"
    baseline = files.copy()
    files["src/leaf.py"] = b"VALUE = 2\n"
    before, after = _selection_snapshots(baseline, files)
    pair, policy = _inputs(before, after)
    product, _ = _GRAPH.pytest_scopes
    result = select(
        before,
        after,
        pair,
        replace(policy, provider=replace(_GRAPH, pytest_scopes=(product,))),
    )
    assert result.mode == "full"
    assert _witnesses(result, b"src/leaf.py")
    assert any(
        r.code == "pytest-collection-scope-missing"
        for r in result.paths[0].uncertainties
    )


def test_project_manifest_traces_measured_grok_fixture(repo):
    source = _PRODUCT + "test_grok.py"
    fixture = _PRODUCT + "fixtures/grok/headless.json"
    node = source + "::test_headless_projection_is_only_corroboration"
    _write(repo, source, b"")
    _write(repo, fixture, b"[]")
    # The real manifest's other declarations must resolve on both snapshots.
    manifest = _EDGES
    for declaration in json.loads(manifest)["edges"]:
        for field in ("consumer", "input"):
            endpoint = declaration[field]
            if not (repo.root / endpoint).exists():
                _write(repo, endpoint, b"")
    base = repo.commit()
    _write(repo, fixture, b'[{"requestId":"changed"}]')
    before, after = _snapshots(repo, base)
    old, old_expected = _inventory(before, extra=(_NODE, _OPTIONAL, node))
    new, new_expected = _inventory(after, extra=(_NODE, _OPTIONAL, node))
    pair = InventoryPair(old, new)
    policy = SelectionPolicy(old_expected, new_expected, _GRAPH, manifest)

    assert select(before, after, pair, replace(policy, manifest=_EMPTY)).mode == "full"
    result = select(before, after, pair, policy)
    assert result.mode == "selected"
    assert _key(node) in result.selected
    assert _key(_NODE) not in result.selected
    trace = _witnesses(result, fixture.encode(), _key(node))["after"]
    assert [(hop.kind, hop.consumer, hop.rules) for hop in trace.hops] == [
        ("fixture", source.encode(), ("grok-headless-fixture",)),
    ]

    unknown = UnresolvedScope(source.encode(), "runtime-input-unknown", "", None)
    fallback = select(
        before,
        after,
        pair,
        replace(policy, provider=replace(_GRAPH, incomplete_inputs=(unknown,))),
    )
    assert fallback.mode == "full"
    assert _key(node) in fallback.selected


@pytest.mark.parametrize(
    "hidden_source",
    [
        b"from pkg import *\ndef test_hidden(): assert changed.enabled\n",
        b"pytest_plugins = ('pkg.changed',)\ndef test_hidden(enabled): assert enabled\n",
        (
            b"import importlib\n"
            b"from importlib.machinery import SourceFileLoader\n"
            b"importlib.import_module('pkg.other')\n"
            b"def test_hidden():\n"
            b"    assert SourceFileLoader('hidden', 'src/pkg/changed.py').load_module().enabled\n"
        ),
    ],
)
def test_probe_falls_back_with_direct_and_hidden_obligations(repo, hidden_source):
    hidden = _PRODUCT + "test_grok.py"
    node = hidden + "::test_hidden"
    _write(repo, "src/pkg/__init__.py", b"__all__ = ['changed']\n")
    _write(repo, "src/pkg/other.py", b"")

    def changed_module(enabled):
        return (
            f"import pytest\nenabled = {enabled}\n"
            "@pytest.fixture(name='enabled')\ndef enabled_fixture(): return enabled\n"
        ).encode()

    _write(repo, "src/pkg/changed.py", changed_module(True))
    _write(repo, _TARGET, b"from pkg import changed\ndef test_use(): assert changed\n")
    _write(repo, hidden, hidden_source)
    base = repo.commit()
    _write(repo, "src/pkg/changed.py", changed_module(False))
    repo.commit()
    before, after = resolve(repo.root, ProbeRequest(_REPO, "head", base))
    old, old_expected = _inventory(before, extra=(_NODE, _OPTIONAL, node))
    new, new_expected = _inventory(after, extra=(_NODE, _OPTIONAL, node))
    provider = replace(_GRAPH, external_modules=("importlib", "pytest"))
    result = select(
        before,
        after,
        InventoryPair(old, new),
        SelectionPolicy(old_expected, new_expected, provider, _EMPTY),
    )
    assert result.mode == "full"
    assert {_key(_NODE), _key(node)} <= set(result.selected)
    assert any(witness.key == _key(_NODE) for witness in result.witnesses)
    assert any(
        item.reader == hidden.encode()
        for path in result.paths
        for item in path.uncertainties
    )


def test_probe_pr_path_mismatch_keeps_complete_candidate_assignment(repo):
    _write(repo, "deleted.txt", b"delete on head only\n")
    divergence = repo.commit()
    _write(repo, "base.txt", b"base advance\n")
    base = repo.commit()
    repo.detach(divergence)
    (repo.root / "deleted.txt").unlink()
    head = repo.commit()
    repo.detach(base)
    _write(repo, _TARGET, b"VALUE = 1\n")
    kept = repo.commit()
    tested_tree = repo.tree(kept)
    tested = repo.commit_tree(tested_tree, (base, head), "PR")
    before, after = resolve(
        repo.root, ProbeRequest(_REPO, "pr", base, head, tested, tested_tree)
    )
    pair, policy = _inputs(before, after)
    result = select(before, after, pair, policy)
    assert result.mode == "full"
    (mismatch,) = (
        reason for reason in result.reasons if reason.startswith("pr-path-set-mismatch")
    )
    assert "divergence-only (b'deleted.txt',)" in mismatch
    assert f"tested-only ({_TARGET.encode()!r},)" in mismatch
    assert _key(_NODE) in result.selected
    assert len(result.selected) == len(json.loads(pair.after)["obligations"])


def test_probe_shared_input_forces_full_when_reached_transitively(repo):
    _write(repo, "src/leaf.py", b"VALUE = 1\n")
    _write(repo, "src/transit.py", b"import leaf\n")
    _write(repo, _TARGET, b"import transit\n")
    base = repo.commit()
    _write(repo, "src/leaf.py", b"VALUE = 2\n")
    repo.commit()
    before, after = resolve(repo.root, ProbeRequest(_REPO, "head", base))
    pair, policy = _inputs(before, after)
    manifest = _manifest(rules=[_rule("conditional", "src/transit.py", "shared-input")])
    result = select(before, after, pair, replace(policy, manifest=manifest))
    assert result.mode == "full"
    assert _witnesses(result, b"src/leaf.py")
    assert {
        item.side
        for item in result.paths[0].uncertainties
        if item.rule == "conditional"
    } == {
        "before",
        "after",
    }


@pytest.mark.parametrize(
    ("source", "target", "mode", "reason"),
    [
        (b"import pkg.missing\n", "pkg/leaf", "selected", "unresolved-import"),
        (b"import missing\n", "pkg/leaf", "selected", "unresolved-import"),
        (
            b"import pkg.missing\nimport pkg.leaf\n",
            "pkg/leaf",
            "full",
            "unresolved-import",
        ),
        (
            b"from importlib.util import find_spec\nfind_spec('pkg.leaf')\n",
            "pkg/leaf",
            "full",
            "dynamic-import",
        ),
        (
            b"import importlib\nimportlib.util.find_spec('pkg')\n",
            "pkg/__init__",
            "full",
            "dynamic-import",
        ),
    ],
)
def test_probe_import_uncertainty_matches_the_target_or_reached_reader(
    repo, source, target, mode, reason
):
    hidden = _PRODUCT + "test_grok.py"
    node = hidden + "::test_hidden"
    path = f"src/{target}.py"
    _write(repo, "src/pkg/__init__.py", b"")
    _write(repo, "src/pkg/leaf.py", b"")
    direct_import = (
        b"import pkg\n" if target.endswith("__init__") else b"import pkg.leaf\n"
    )
    _write(repo, _TARGET, direct_import)
    _write(repo, hidden, source)
    base = repo.commit()
    _write(repo, path, b"VALUE = 1\n")
    repo.commit()
    before, after = resolve(repo.root, ProbeRequest(_REPO, "head", base))
    old, old_expected = _inventory(before, extra=(_NODE, _OPTIONAL, node))
    new, new_expected = _inventory(after, extra=(_NODE, _OPTIONAL, node))
    provider = replace(_GRAPH, external_modules=("importlib",))
    result = select(
        before,
        after,
        InventoryPair(old, new),
        SelectionPolicy(old_expected, new_expected, provider, _EMPTY),
    )
    assert result.mode == mode
    assert _witnesses(result, path.encode())
    (disposition,) = result.paths
    records = (
        disposition.uncertainties
        if mode == "full"
        else disposition.disjoint_uncertainties
    )
    assert {
        item.side
        for item in records
        if item.reader == hidden.encode() and item.code == reason
    } == {"before", "after"}
    assert (_key(node) in result.selected) == (mode == "full")


def test_probe_cannot_discard_imports_through_a_mutated_package_path(repo):
    hidden = _PRODUCT + "test_grok.py"
    node = hidden + "::test_hidden"
    _write(
        repo,
        "src/pkg/__init__.py",
        b"from pathlib import Path\n__path__.append(str(Path(__file__).parents[1] / 'alt'))\n",
    )
    _write(repo, "src/alt/__init__.py", b"")
    _write(repo, "src/alt/leaf.py", b"enabled = True\n")
    _write(repo, _TARGET, b"from alt import leaf\ndef test_use(): assert leaf\n")
    _write(
        repo, hidden, b"import pkg.leaf\ndef test_hidden(): assert pkg.leaf.enabled\n"
    )
    base = repo.commit()
    _write(repo, "src/alt/leaf.py", b"enabled = False\n")
    repo.commit()
    before, after = resolve(repo.root, ProbeRequest(_REPO, "head", base))
    old, old_expected = _inventory(before, extra=(_NODE, _OPTIONAL, node))
    new, new_expected = _inventory(after, extra=(_NODE, _OPTIONAL, node))
    provider = replace(_GRAPH, external_modules=("pathlib",))
    result = select(
        before,
        after,
        InventoryPair(old, new),
        SelectionPolicy(old_expected, new_expected, provider, _EMPTY),
    )
    assert _witnesses(result, b"src/alt/leaf.py")
    assert result.mode == "full"
    assert _key(node) in result.selected
    assert {
        item.side
        for path in result.paths
        for item in path.uncertainties
        if item.code == "package-search-path"
    } == {"before", "after"}
