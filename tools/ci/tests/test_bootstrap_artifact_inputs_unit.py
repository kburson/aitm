"""Verify exact bootstrap input binding through injected Git and artifact ports."""

import json
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace

import pytest
from test_ci_bootstrap import BASE, HEAD, TESTED, TREE, FakeGit

from tools.ci import ci_bootstrap as bootstrap


@pytest.mark.parametrize(
    "reply", ["[]", '{"sha":"bad","encoding":"base64","content":"YWJj"}']
)
def test_historical_blob_refuses_malformed_or_unbound_provider_document(reply):
    source = bootstrap.HistoricalBlobs(
        SimpleNamespace(rest=lambda *args, **kwargs: reply)
    )
    with pytest.raises(
        bootstrap.BootstrapError, match="unexpected historical Git blob"
    ):
        source.read("a" * 40, "b" * 64)


def test_historical_blob_refuses_invalid_base64_even_with_matching_oid():
    document = {"sha": "a" * 40, "encoding": "base64", "content": "invalid?"}
    transport = SimpleNamespace(rest=lambda *args, **kwargs: json.dumps(document))
    with pytest.raises(
        bootstrap.BootstrapError, match="invalid historical Git blob bytes"
    ):
        bootstrap.HistoricalBlobs(transport).read("a" * 40, "b" * 64)


def test_unbound_git_revision_and_partial_pr_inputs_fail_closed():
    git = FakeGit()
    git.commit = "unbound"
    with pytest.raises(bootstrap.BootstrapError, match="exact Git object ID"):
        bootstrap.ExactInputs(git, None, "unbound", None)
    git.commit = TESTED
    with pytest.raises(bootstrap.BootstrapError, match="inputs are incomplete"):
        bootstrap.ExactInputs(git, BASE, TESTED, None)


def test_push_selection_does_not_request_a_trusted_base():
    git = FakeGit()
    inputs = bootstrap.ExactInputs(git, None, TESTED, None)
    with pytest.raises(bootstrap.BootstrapError, match="trusted base is required"):
        inputs.base_files(bootstrap.POLICY)
    selected = bootstrap.selection(inputs, None)
    assert selected["mode"] == "full" and selected["source"] == "push"


@pytest.mark.parametrize("historical", [True, False])
def test_bootstrap_base_needs_both_observer_inputs_or_exact_historical_pin(historical):
    git = FakeGit()
    base = bootstrap.BOOTSTRAP_BASE if historical else BASE
    git.direct_parents = (base, HEAD)
    git.files[base] = {}
    inputs = bootstrap.ExactInputs(git, base, TESTED, HEAD)
    with pytest.raises(bootstrap.BootstrapError, match="package inputs are incomplete"):
        bootstrap.base_inputs(inputs)
    git.add(base, bootstrap.LOCK, b"lock")
    git.add(base, bootstrap.CONFIGURATION, b"config")
    if historical:
        assert bootstrap.base_inputs(inputs) == (
            {bootstrap.LOCK: b"lock", bootstrap.CONFIGURATION: b"config"},
            None,
            None,
        )
    else:
        with pytest.raises(
            bootstrap.BootstrapError, match="observer inputs are incomplete"
        ):
            bootstrap.base_inputs(inputs)
    git.add(base, bootstrap.OBSERVER, b"observer")
    with pytest.raises(
        bootstrap.BootstrapError, match="observer inputs are incomplete"
    ):
        bootstrap.base_inputs(inputs)


def test_bootstrap_artifact_adapter_preserves_exact_observer_and_receipt_bytes():
    changes = []

    class MemoryPath:
        def __init__(self, name):
            self.name = name

        def __truediv__(self, name):
            return MemoryPath(self.name + "/" + name)

        def mkdir(self, **options):
            changes.append((self.name, "mkdir", options))

        def write_text(self, value, *, encoding):
            changes.append((self.name, "text", value.encode(encoding)))

        def write_bytes(self, value):
            changes.append((self.name, "bytes", value))

    artifacts = bootstrap.BootstrapArtifacts(MemoryPath("/scratch"))
    artifacts.receipt("selection.json", {"mode": "full", "key": "exact"})
    artifacts.observer(b"\r\nobserver", b'{"policy":0}')
    assert changes == [
        ("/scratch/evidence", "mkdir", {"parents": True, "exist_ok": True}),
        (
            "/scratch/evidence/selection.json",
            "text",
            b'{"key": "exact", "mode": "full"}\n',
        ),
        ("/scratch/observer", "mkdir", {}),
        ("/scratch/observer/pytest_evidence.py", "bytes", b"\r\nobserver"),
        ("/scratch/observer/policy.json", "bytes", b'{"policy":0}'),
    ]


@pytest.mark.parametrize(
    ("event", "lane", "selected_mode"),
    [
        ("push", "tested", "full"),
        ("pull_request", "base", "checks"),
        ("pull_request", "tested", "full"),
        ("pull_request", "base", "full"),
    ],
)
def test_bootstrap_cli_publishes_only_inputs_required_by_lane(
    monkeypatch, capsys, event, lane, selected_mode
):
    git = FakeGit()
    git.add(BASE, bootstrap.LOCK, b"lock")
    git.add(BASE, bootstrap.CONFIGURATION, b"runtime-config")
    git.add(BASE, bootstrap.OBSERVER, b"pinned observer")
    git.add(BASE, bootstrap.POLICY, b"pinned policy")
    git.add(TESTED, f"{bootstrap.PRODUCT}fixture.py", b"candidate")
    monkeypatch.setattr(Path, "resolve", lambda candidate: candidate)
    monkeypatch.setattr(bootstrap, "TrustedGit", lambda checkout: git)
    monkeypatch.setattr(
        bootstrap, "selection", lambda inputs, pull_number: {"mode": selected_mode}
    )
    output = {}

    class Artifacts:
        def __init__(self, root):
            assert root == Path("/scratch")

        def receipt(self, name, document):
            output[name] = document

        def observer(self, observer, policy):
            output["observer"] = observer, policy

    monkeypatch.setattr(bootstrap, "BootstrapArtifacts", Artifacts)
    args = [
        lane,
        "--event",
        event,
        "--repository",
        "/checkout",
        "--output",
        "/scratch",
        "--tested",
        TESTED,
        "--runner",
        "linux-fixture",
        "--image",
        "trusted",
        "--runtime",
        "python",
    ]
    if event == "pull_request":
        args.extend(("--base", BASE, "--head", HEAD, "--pull-number", "10"))
    assert bootstrap.main(args) == 0
    assert output["selection.json"] == {"mode": selected_mode}
    if lane == "tested":
        assert output["product-inventory.json"] == ["src/aitm_usage/fixture.py"]
    if event == "push" or selected_mode == "checks":
        assert "expected-base.json" not in output and "observer" not in output
        return
    assert output["expected-base.json"] == {
        "base": BASE,
        "tree": TREE,
        "runtime": "python",
        "runner": "linux-fixture",
        "image": "trusted",
        "observer": sha256(b"pinned observer").hexdigest(),
        "policy": sha256(b"pinned policy").hexdigest(),
        "lock": sha256(b"lock").hexdigest(),
        "configuration": sha256(b"runtime-config").hexdigest(),
    }
    if lane == "base":
        assert output["observer"] == (b"pinned observer", b"pinned policy")
        assert capsys.readouterr().out == "3\n"
    else:
        assert "observer" not in output
