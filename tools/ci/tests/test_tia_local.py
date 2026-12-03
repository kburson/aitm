import json
import os
import shutil
import subprocess
import sys
from contextlib import nullcontext
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from tia import local
from tia.selection import EvidenceIdentity, Selection
from tia_local_fixture import LocalWorkflow

_SOURCE = Path(__file__).resolve().parents[3]
_PYTHONPATH = os.pathsep.join(map(str, (_SOURCE, _SOURCE / "tools/ci")))
_PRODUCT = "packages/aitm-usage"
_SAMPLE = f"{_PRODUCT}/src/aitm_usage/sample.py"
_ACCOUNTING = f"{_PRODUCT}/tests/test_accounting.py"
_CLI = "tools/ci/tests/test_cli_evidence.py::test_usage_console_help"
_SERVICE = f"{_PRODUCT}/tests/test_service.py::test_one_shot_status_uses_collecting_subprocess_pid"
_OTHER = f"{_PRODUCT}/tests/test_codex.py::test_unaffected"
_PARAM = _ACCOUNTING + "::test_value[1]"


def _write(repo, name, contents):
    path = repo / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(contents, encoding="utf-8")


def _node(repo, nodeid, label=None):
    path, name = nodeid.split("::", 1)
    path = repo / path
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as stream:
        if label:
            stream.write(
                f"\ndef {name}(pytestconfig):\n"
                "    import subprocess, sys\n"
                "    import pytest_evidence\n"
                "    child = subprocess.Popen([sys.executable, '-c', 'pass'])\n"
                f"    pytest_evidence.record_child(pytestconfig, {label!r}, child.pid, child.wait())\n"
            )
        else:
            stream.write(f"\ndef {name}():\n    assert True\n")


@pytest.fixture
def checkout(tmp_path, monkeypatch, request):
    repo = tmp_path / "work"
    repo.mkdir()
    workflow = LocalWorkflow(repo, tmp_path / "git-state.json", monkeypatch, request)
    for path in (
        "tools/ci/policy.json",
        "tools/ci/pytest_evidence.py",
        "tools/ci/tia/suites.json",
        "tools/ci/tia/edges.json",
        f"{_PRODUCT}/pyproject.toml",
        f"{_PRODUCT}/uv.lock",
    ):
        (repo / path).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(_SOURCE / path, repo / path)
    for path, text in {
        _SAMPLE: "VALUE = 1\n",
        f"{_PRODUCT}/src/aitm_usage/__init__.py": "",
        f"{_PRODUCT}/src/aitm_usage/cli.py": "def main():\n    return 0\n",
        _ACCOUNTING: (
            "import pytest\nfrom aitm_usage import sample\n\n"
            "@pytest.mark.parametrize('value', [1])\n"
            "def test_value(value):\n    assert sample.VALUE >= value\n"
        ),
    }.items():
        _write(repo, path, text)
    policy = json.loads((repo / "tools/ci/policy.json").read_bytes())
    for node in policy["required_tests"]:
        _node(repo, node, "service-one-shot" if node == _SERVICE else None)
    _node(repo, _CLI, "cli-help")
    _node(repo, _OTHER)
    suites = json.loads((repo / "tools/ci/tia/suites.json").read_bytes())
    targets = suites["profiles"]["ci-helpers"]["targets"]
    policy["helpers"] = [target.replace("tests/test_", "") for target in targets]
    _write(repo, "tools/ci/policy.json", json.dumps(policy))
    for target in targets:
        _node(repo, target + "::test_helper")
    return workflow, workflow.git.commit()


def _cli(workflow, base, flag, **injected):
    return workflow.cli(
        "--base",
        base,
        flag,
        bypass_capabilities=True,
        env={**os.environ, "PYTHONPATH": _PYTHONPATH, **injected},
    )


def test_collection_uses_the_same_verified_bytes_for_policy_and_control_digests(
    monkeypatch,
):
    inputs = {
        local._SUITES: b"suite declarations",
        local._POLICY: b"policy declarations",
        local._CONFIG: b"pytest configuration",
        local._LOCK: b"locked dependencies",
    }
    source = SimpleNamespace(entries={_ACCOUNTING.encode(): ("100644", "fixture")})
    receipt = {
        "schema": "aitm.pytest-evidence/v1",
        "collected": [_PARAM],
        "deselected": [],
        "reports": [],
        "children": [],
        "exit_code": 0,
    }
    invocation = local._Invocation(0, 0, json.dumps(receipt).encode(), "")
    reads = []

    def read_verified(copy, paths):
        assert copy is source
        paths = tuple(paths)
        assert len(paths) == len(inputs) and set(paths) == set(inputs)
        reads.append(paths)
        return inputs

    def policy(suite):
        assert suite == local.SuitePolicy(
            inputs[local._SUITES], inputs[local._POLICY], "full"
        )
        return SimpleNamespace(
            workloads={"full": {"required_pairs": [("product-base", "portable")]}},
            profiles={"product-base": {"targets": [_ACCOUNTING]}},
        )

    def classify(raw, suite):
        (scope,) = json.loads(raw)["scopes"]
        assert scope["controls"] == {
            "configuration": sha256(inputs[local._CONFIG]).hexdigest(),
            "lock": sha256(inputs[local._LOCK]).hexdigest(),
            "policy": sha256(suite.ci103).hexdigest(),
            "suites": sha256(suite.suites).hexdigest(),
        }
        assert scope["items"] == [{"nodeid": _PARAM, "disposition": "collected"}]
        return json.dumps({"scopes": [scope], "obligations": scope["items"]}).encode()

    def run_pytest(profile, targets, *, collect):
        assert (profile, targets, collect) == ("product-base", (_ACCOUNTING,), True)
        return invocation

    runtime = SimpleNamespace(
        source=source,
        root=Path("/unobservable/runtime"),
        observer_sha256="observer",
        verify=lambda: None,
        pytest=run_pytest,
    )
    monkeypatch.setattr(
        local, "_FILESYSTEM", SimpleNamespace(read_verified=read_verified)
    )
    monkeypatch.setattr(local, "_prepare", lambda *args, **kwargs: runtime)
    monkeypatch.setattr(local.t02, "_policy", policy)
    monkeypatch.setattr(local, "classify", classify)
    snapshot = SimpleNamespace(repository="fixture/checkout", digest="snapshot-digest")
    result = local._collect(snapshot, Path("/unobservable/scratch"))
    assert len(reads) == 1
    assert result.expected.suite_policy.suites == inputs[local._SUITES]
    assert result.expected.suite_policy.ci103 == inputs[local._POLICY]
    assert result.expected.inventory_sha256 == sha256(result.raw).hexdigest()


@pytest.mark.parametrize("refused", [False, True], ids=["verified", "refused"])
def test_plan_uses_candidate_verified_edges_or_falls_back(monkeypatch, refused):
    source = object()
    edges = b"verified dependency edges"
    before = object()
    after = SimpleNamespace(changes=())
    runtime = SimpleNamespace(
        source=source, root=Path("/unobservable/runtime"), observer_sha256="observer"
    )
    expected = local.InventoryExpectation(
        "inventory", local.SuitePolicy(b"suites", b"policy", "full"), ()
    )
    row = {
        "provider": "pytest",
        "owner": "aitm-usage",
        "platform_scope": "portable",
        "nodeid": _PARAM,
    }
    baseline = local._Collected(runtime, b"baseline", expected, (row,), {})
    candidate = local._Collected(runtime, b"candidate", expected, (row,), {})
    observed = []

    def read_verified(copy, paths):
        assert (copy, tuple(paths)) == (source, (local._EDGES,))
        observed.append("read")
        if refused:
            raise local.Refusal("copy-drift: unverified dependency edges")
        return {local._EDGES: edges}

    def select(actual_before, actual_after, inventories, policy):
        assert (actual_before, actual_after) == (before, after)
        assert (inventories.before, inventories.after) == (b"baseline", b"candidate")
        assert policy.manifest == edges
        observed.append("select")
        identity = EvidenceIdentity("snapshot", "inventory", "suites", "policy")
        return Selection("selected", identity, identity, selected=(local._key(row),))

    monkeypatch.setattr(local, "_snapshot_data", lambda *_: {})
    monkeypatch.setattr(
        local,
        "_collect",
        lambda snapshot, *_args, **_kw: baseline if snapshot is before else candidate,
    )
    monkeypatch.setattr(local, "select", select)
    monkeypatch.setattr(
        local, "_FILESYSTEM", SimpleNamespace(read_verified=read_verified)
    )
    plan, collected = local._plan(before, after, Path("/unobservable/scratch"))
    assert collected is candidate and plan["selected"] == [row]
    if refused:
        assert plan["mode"] == "full"
        assert plan["reasons"] == ["selector: copy-drift: unverified dependency edges"]
        assert observed == ["read"]
    else:
        assert plan["mode"] == "selected"
        assert observed == ["read", "select"]


def test_local_dirty_snapshot_never_mints_hosted_proof(checkout):
    workflow, base = checkout
    repo = workflow.root
    _write(repo, _SAMPLE, "VALUE = 2\n")
    observed = _cli(
        workflow,
        base,
        "--plan",
        PYTEST_ADDOPTS=f"--ignore={_ACCOUNTING}",
        PYTEST_PLUGINS="missing_ambient_plugin",
    )
    assert observed.returncode == 0, observed.stderr
    data = json.loads(observed.stdout)
    plan = data["plan"]
    assert data["result"] is None
    assert plan["provenance"] == "local_advisory"
    assert plan["mode"] == "selected"
    assert plan["snapshot"]["base"] == base
    assert plan["snapshot"]["before"] != plan["snapshot"]["after"]
    assert plan["changes"][0]["new"]["hex"] == _SAMPLE.encode().hex()
    assert any(row["nodeid"] == _PARAM for row in plan["selected"])
    assert not any(row["nodeid"] == _OTHER for row in plan["selected"])
    assert "hosted_collection_proof" not in observed.stdout
    assert (repo / _SAMPLE).read_text() == "VALUE = 2\n"


def test_selected_run_reports_real_failure_and_plan_identity(checkout):
    workflow, base = checkout
    repo = workflow.root
    _write(repo, _SAMPLE, "VALUE = 0\n")
    observed = _cli(workflow, base, "--run")
    assert observed.returncode == 1, observed.stderr
    data = json.loads(observed.stdout)
    plan, result = data["plan"], data["result"]
    assert plan["mode"] == "selected"
    assert result["provenance"] == "local_advisory"
    assert result["status"] == "failed"
    assert result["exit_code"] == 1
    assert result["profiles"][0]["returncode"] == 1
    assert {row["nodeid"]: row["outcome"] for row in result["profiles"][0]["outcomes"]}[
        _PARAM
    ] == "failed"
    assert result["plan_sha256"] == local._digest(local._canonical(plan))


def test_selection_failure_runs_entire_applicable_suite(checkout, monkeypatch, capsys):
    workflow, base = checkout
    repo = workflow.root
    _write(repo, _SAMPLE, "VALUE = 2\n")
    monkeypatch.setattr(local, "_capabilities", lambda _: None)
    monkeypatch.chdir(repo)

    def broken(*args):
        raise RuntimeError("selector fixture failure")

    monkeypatch.setattr(local, "select", broken)
    assert local.main(["--base", base, "--run"]) == 0
    data = json.loads(capsys.readouterr().out)
    plan, result = data["plan"], data["result"]
    assert plan["mode"] == "full"
    assert any("selector fixture failure" in reason for reason in plan["reasons"])
    assert result["status"] == "passed"
    selected = [row["nodeid"] for row in plan["selected"]]
    assert len(selected) == len(set(selected))
    assert {_PARAM, _OTHER, _CLI, _SERVICE} <= set(selected)
    assert result["executed"] == len(selected)
    assert {
        row["label"] for item in result["profiles"] for row in item["children"]
    } == {
        "cli-help",
        "service-one-shot",
    }


def test_stops_on_checkout_drift_before_execution(checkout, monkeypatch, capsys):
    workflow, base = checkout
    repo = workflow.root
    _write(repo, _SAMPLE, "VALUE = 2\n")
    monkeypatch.setattr(local, "_capabilities", lambda _: None)
    monkeypatch.chdir(repo)
    build = local._plan

    def drift(*args):
        result = build(*args)
        _write(repo, _SAMPLE, "VALUE = 4\n")
        return result

    monkeypatch.setattr(local, "_plan", drift)
    assert local.main(["--base", base, "--run"]) == 2
    data = json.loads(capsys.readouterr().out)
    assert data["result"]["status"] == "refused"
    assert data["result"]["executed"] == 0
    assert any("snapshot-drift" in error for error in data["result"]["errors"])


def test_unsupported_capability_refuses_before_pytest(checkout, monkeypatch, capsys):
    workflow, base = checkout
    repo = workflow.root
    monkeypatch.chdir(repo)
    probe = Mock(side_effect=local.Refusal("capability: unsupported host"))
    monkeypatch.setattr(local, "_FILESYSTEM", SimpleNamespace(probe_capabilities=probe))
    plan = Mock(side_effect=AssertionError("unsupported capability reached collection"))
    monkeypatch.setattr(local, "_plan", plan)
    assert local.main(["--base", base, "--run"]) == 2
    data = json.loads(capsys.readouterr().out)
    assert data["plan"]["mode"] == "unavailable"
    assert data["plan"]["reasons"] == ["capability: unsupported host"]
    assert data["result"]["executed"] == 0
    probe.assert_called_once()
    plan.assert_not_called()


def test_missing_child_is_not_a_local_pass(checkout):
    workflow, base = checkout
    repo = workflow.root
    _write(repo, _CLI.split("::")[0], "def test_usage_console_help():\n    pass\n")
    observed = _cli(workflow, base, "--run")
    assert observed.returncode == 2, observed.stderr
    result = json.loads(observed.stdout)["result"]
    assert result["status"] == "failed"
    assert any(
        "cli-help" in error
        for profile in result["profiles"]
        for error in profile["errors"]
    )


def test_bad_base_ref_reports_unavailable(checkout):
    workflow, _ = checkout
    observed = _cli(workflow, "--not-a-ref", "--plan")
    # An option-like value belongs after --base=, not in the Git option list.
    assert observed.returncode == 2
    observed = workflow.cli(
        "--base=--not-a-ref",
        "--plan",
        bypass_capabilities=False,
        env={**os.environ, "PYTHONPATH": _PYTHONPATH},
    )
    assert observed.returncode == 2
    assert json.loads(observed.stdout)["plan"]["mode"] == "unavailable"


def test_candidate_collection_that_mutates_copy_is_refused(checkout):
    workflow, base = checkout
    repo = workflow.root
    _write(
        repo,
        f"{_PRODUCT}/tests/conftest.py",
        "from pathlib import Path\n\n"
        "def pytest_sessionfinish(session):\n"
        f"    Path({_SAMPLE!r}).write_text('VALUE = 9\\n')\n",
    )
    result = _cli(workflow, base, "--run")
    assert result.returncode == 2, result.stderr
    document = json.loads(result.stdout)
    assert document["plan"]["mode"] == "unavailable"
    assert any("copy-drift" in error for error in document["plan"]["reasons"])
    assert document["result"]["executed"] == 0
    assert (repo / _SAMPLE).read_text() == "VALUE = 1\n"


def test_nested_pytest_cache_stays_outside_bound_source(tmp_path, monkeypatch):
    directory = tmp_path / "runtime"
    source = directory / "source"
    observer = directory / "observer" / "pytest_evidence.py"
    task = directory / "run-" / "ci-helpers"
    task_files = SimpleNamespace(
        root=task, receipt=task / "receipt.json", private=task / "temp"
    )
    raw = b"observer\r\n"
    cache_paths = {b".pytest_cache": ("120000", "cache-link-digest")}
    reported_cache = directory / "reported-cache"
    checkout = tmp_path / "application"
    filesystem_calls = []

    def record(name, result=None):
        def observe(*args, **options):
            filesystem_calls.append((name, args, options))
            return result

        return observe

    runtime_directory = SimpleNamespace(root=directory, identity=object())
    filesystem = SimpleNamespace(
        create_runtime=record("create", runtime_directory),
        link_pytest_caches=record("caches", cache_paths),
        stage_observer=record("stage", (observer, raw)),
        uv_cache_directory=record("uv-cache", directory / "uv-cache"),
        observer_bytes=record("observer", raw),
        start_invocation=record("task", task_files),
        read_receipt=record("receipt", b'{"collected":["node"]}'),
    )
    copy = local._Copy(source, None, frozenset(), {})
    monkeypatch.setattr(local._Copy, "verify", lambda self: None)
    monkeypatch.setattr(local, "_freeze", lambda snapshot, root: copy)
    monkeypatch.setattr(local, "_RUNTIME_FILESYSTEM", filesystem, raising=False)
    monkeypatch.setattr(
        local.UvRuntime, "installed", lambda: local.UvRuntime(Path("/fixture/uv"))
    )
    launches = []

    def capture(argv, *, cwd, env, **options):
        assert options["check"] is False
        launches.append((argv, cwd, env))
        stdout = (
            os.fsencode(reported_cache) + b"\n"
            if argv[1:3] == ["cache", "dir"]
            else b""
        )
        return subprocess.CompletedProcess(argv, 0, stdout, b"")

    monkeypatch.setattr(subprocess, "run", capture)
    runtime = local._prepare(object(), directory, inspected_checkout=checkout)
    assert runtime.source.entries == cache_paths
    invocation = runtime.pytest("ci-helpers", ("tests/test_policy.py",), collect=False)
    assert invocation.raw == b'{"collected":["node"]}'
    assert filesystem_calls == [
        ("create", (directory,), {}),
        ("caches", (source, directory, Path(_PRODUCT)), {}),
        (
            "stage",
            (runtime.source, "tools/ci/pytest_evidence.py", runtime_directory),
            {},
        ),
        ("uv-cache", (reported_cache, directory, source, checkout), {}),
        ("observer", (directory, observer), {}),
        ("observer", (directory, observer), {}),
        ("task", (directory, "ci-helpers"), {"collect": False, "private_temp": True}),
        ("receipt", (task_files,), {}),
    ]
    assert filesystem_calls[-1][1][0] is task_files
    assert launches[2][1] == source
    assert launches[2][2]["AITM_CI_PYTEST_EVIDENCE"] == str(task_files.receipt)
    assert launches[2][2]["TMPDIR"] == str(task_files.private)
    assert not directory.exists()

    def refuse(*args, **options):
        raise PermissionError("could not allocate private task")

    filesystem.start_invocation = refuse
    with pytest.raises(PermissionError, match="private task"):
        runtime.pytest("ci-helpers", ("tests/test_policy.py",), collect=False)
    assert len(launches) == 3

    def refuse_observer(*args):
        raise local.Refusal("captured observer changed")

    filesystem.stage_observer = refuse_observer
    with pytest.raises(local.Refusal, match="captured observer changed"):
        local._prepare(object(), directory, inspected_checkout=checkout)
    assert len(launches) == 3


def test_native_fixtures_avoid_the_shared_temporary_ancestor(
    tmp_path, monkeypatch, capsys
):
    checkout = tmp_path / "application"
    private = tmp_path / "chosen-cache" / "private"
    seen = []

    def scratch(root, *, prefix, checkout_error):
        assert prefix == "aitm-tia-local-"
        assert (
            checkout_error
            == "runtime: temporary directory must be outside the checkout"
        )
        seen.append(root)
        return nullcontext(private)

    snapshot = SimpleNamespace(digest="same")
    monkeypatch.setattr(
        local, "_request", lambda base: (SimpleNamespace(root=checkout), object())
    )
    monkeypatch.setattr(local, "_local", lambda *args, **kwargs: (snapshot, snapshot))
    monkeypatch.setattr(
        local, "_RUNTIME_FILESYSTEM", SimpleNamespace(scratch=scratch), raising=False
    )
    monkeypatch.setattr(local, "_capabilities", lambda root: seen.append(root))
    monkeypatch.setattr(local, "_recheck", lambda *args: None)

    def inspect(before, after, root):
        seen.append(root)
        return local._unavailable("fixture stops after allocating scratch"), None

    monkeypatch.setattr(local, "_plan", inspect)
    assert local.main(["--base", "chosen", "--plan"]) == 2
    assert json.loads(capsys.readouterr().out)["plan"]["provenance"] == "local_advisory"
    assert seen == [checkout, private, private]


def test_portable_capability_probe_on_private_filesystem(tmp_path, monkeypatch):
    monkeypatch.setattr(local, "__file__", str(tmp_path / "tools/ci/tia/local.py"))
    _write(
        tmp_path,
        f"{_PRODUCT}/src/aitm_usage/host_fs.py",
        "raise AssertionError('candidate Python ran in the planner')\n",
    )
    launch = Mock(side_effect=AssertionError("capability check started a process"))
    monkeypatch.setattr(subprocess, "Popen", launch)
    probe_root = tmp_path / "private"
    probe_root.mkdir(mode=0o700)
    local._FILESYSTEM.probe_capabilities(probe_root)
    assert list(probe_root.iterdir()) == []
    launch.assert_not_called()


def test_stock_runner_accepts_only_the_exact_darwin_procfs_skip(monkeypatch):
    from types import SimpleNamespace

    from tools.ci.tia.working_tree_report import _LINUX_ONLY

    node = min(_LINUX_ONLY)
    phases = [
        {
            "nodeid": node,
            "when": "setup",
            "outcome": "skipped",
            "wasxfail": False,
            "skip_reason": "Requires the Linux proc filesystem",
        },
        {"nodeid": node, "when": "teardown", "outcome": "passed", "wasxfail": False},
    ]
    receipt = {
        "schema": "aitm.pytest-evidence/v1",
        "collected": [node],
        "deselected": [],
        "exit_code": 0,
        "reports": phases,
        "children": [],
    }
    invocation = SimpleNamespace(returncode=0, seconds=0, receipt=lambda: receipt)
    rows = [{"nodeid": node, "optional_skip_reason": None, "required_children": []}]
    monkeypatch.setattr(local.sys, "platform", "darwin")
    result = local._profile_result(invocation, rows)
    assert result["outcomes"] == [{"nodeid": node, "outcome": "skipped"}]
    assert result["errors"] == []
    phases[0]["skip_reason"] = "Different reason"
    assert local._profile_result(invocation, rows)["errors"]

    phases[0]["skip_reason"] = "Requires the Linux proc filesystem"
    monkeypatch.setattr(local.sys, "platform", "linux")
    assert local._profile_result(invocation, rows)["errors"]


def test_capability_probe_does_not_execute_checkout_python(monkeypatch):
    private = Path("/fixture/private")
    probe = Mock()
    command = Mock(side_effect=AssertionError("workflow started a process"))
    monkeypatch.setattr(local, "_FILESYSTEM", SimpleNamespace(probe_capabilities=probe))
    monkeypatch.setattr(local.UvRuntime, "installed", command)
    monkeypatch.setattr(local.PytestRuntime, "run_snapshot", command)

    local._capabilities(private)

    probe.assert_called_once_with(private)
    command.assert_not_called()


def test_profile_receipt_validation_imports_without_pythonpath():
    child = subprocess.run(
        [
            sys.executable,
            "-B",
            "-E",
            "-s",
            "-c",
            "from types import SimpleNamespace\n"
            "from tools.ci.tia import local\n"
            "invocation = SimpleNamespace(returncode=0, seconds=0, receipt=lambda: "
            "{'collected': [], 'reports': [], 'children': []})\n"
            "result = local._profile_result(invocation, [])\n"
            "assert result['errors'] == ['invalid pytest evidence']\n",
        ],
        cwd=_SOURCE,
        capture_output=True,
        text=True,
        check=False,
    )
    assert child.returncode == 0, child.stderr
