"""Exercise real Core C95 with a synthetic committed policy and capture."""

import json
from hashlib import sha256
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from aitm_core.config import CommittedFile
from aitm_core.ext.registry import load_extensions
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.config import (
    ExtensionConfig,
    TestConfig as Config,
    TestSelection as Policy,
)
from aitm_core.models.selection import SelectionRequest
from aitm_core.models.verification import CaptureManifest, CapturedInput
from aitm_core.verification.selection import resolve_test_selection


def fixture(enabled=True):
    source = SourceSnapshot(commit="c" * 40, tree="b" * 40)
    content = CommittedFile(".aitm.toml", b"fixture")
    test = Config(
        command="uv run pytest",
        inputs=(),
        assurance="captured-export",
        prepare_network="deny",
        selection=Policy(strategy="tia", on_unavailable="baseline"),
    )
    policy = SimpleNamespace(
        revision=source.commit,
        tree=source.tree,
        source=content,
        config=SimpleNamespace(
            test=test,
            extensions=ExtensionConfig(enabled=("tia",) if enabled else ()),
            providers=SimpleNamespace(githost="github"),
        ),
    )
    manifest = CaptureManifest(
        authority_store="planning",
        story=517,
        attempt="one",
        binding="tia",
        generation=1,
        branch="refs/heads/example",
        source=source,
        policy=source,
        policy_digest=content.digest,
        declarations=(),
        output_roots=(),
        entries=(
            CapturedInput(
                path="qa/test.py", origin="tracked", digest="d" * 64, executable=False
            ),
        ),
    )
    return policy, SelectionRequest(
        base=SourceSnapshot(commit="e" * 40, tree="a" * 40), manifest=manifest
    )


def document(evidence, request, node="qa/test.py::test_cost"):
    return json.dumps(
        evidence
        | dict(
            request=request.digest,
            inventory=[node],
            mandatory=[],
            owners={"lib/api.ts": [node]},
        )
    ).encode()


@pytest.mark.parametrize(
    "case",
    [
        "enabled",
        "disabled",
        "missing",
        "absent",
        "stale",
        "dynamic",
        "wrong tree",
        "uncaptured",
        "unsupported",
        "bad node",
    ],
)
def test_core_policy(evidence, case, monkeypatch):
    from aitm_tia import extension

    policy, request = fixture(case != "disabled")
    registry = load_extensions(policy, () if case == "missing" else (extension(),))
    node = {
        "uncaptured": "other.py",
        "unsupported": "test.js",
        "bad node": "qa/test.py::",
    }.get(case, "qa/test.py::test_cost")
    if case == "dynamic":
        evidence["uncertainty"] = ["dynamic"]
    if case == "wrong tree":
        evidence["tree"] = "f" * 40
    data = document(evidence, request, node)
    if case == "stale":
        data = data.replace(request.digest.encode(), b"0" * 64)
    monkeypatch.setenv("AITM_TIA_EVIDENCE", "/private/input.json")
    monkeypatch.setenv("AITM_TIA_SHA256", sha256(data).hexdigest())
    if case == "absent":
        monkeypatch.delenv("AITM_TIA_EVIDENCE")
    with patch("pathlib.Path.read_bytes", return_value=data):
        result = resolve_test_selection(request, policy, registry)
    assert result.request_digest == request.digest
    if case == "enabled":
        assert (
            result.mode == "selected"
            and result.command == "uv run pytest -- qa/test.py::test_cost"
        )
    else:
        assert result.mode == "baseline" and result.command == "uv run pytest"
        assert result.fallback == (case in {"absent", "missing", "disabled"})
