import json
import os
import stat
import subprocess
import tarfile
from hashlib import sha1, sha256
from io import BytesIO
from types import SimpleNamespace
from unittest.mock import Mock, call

import ci_fast_story_shadow as shadow
import pytest
from ci_fast_story_shadow import classify_diff, phase_evidence, reviewed_tuple
from pytest_launcher import PytestOptions
from verify_pr import Hold

BASE = "1" * 40
HEAD = "2" * 40
TESTED = "3" * 40
TREE = "4" * 40


def test_shadow_uses_selected_uv_with_isolated_workspace_environment(
    tmp_path, monkeypatch
):
    root = tmp_path / "trusted"
    work = tmp_path / "workspace"
    candidate = work / "source"
    failure = subprocess.CalledProcessError(7, ["uv"])
    runtime = Mock()
    runtime.sync_locked_workspace.side_effect = failure
    collection = Mock()
    monkeypatch.setattr(shadow, "workspace_uv", runtime)
    monkeypatch.setattr(shadow, "workspace_filesystem", Mock())
    monkeypatch.setattr(shadow, "TrustedGit", Mock())
    monkeypatch.setattr(shadow, "verify_checkout", Mock())
    monkeypatch.setattr(shadow, "source_digest", Mock())
    monkeypatch.setattr(shadow, "collect_or_execute", collection)
    monkeypatch.setattr(
        shadow.subprocess, "run", Mock(side_effect=AssertionError("uv bypass"))
    )
    monkeypatch.setenv("PATH", "selected-bin")
    monkeypatch.setenv("LANG", "fixture language")
    monkeypatch.setenv("UV_PYTHON_INSTALL_DIR", "/fixture/python")
    monkeypatch.setenv("UV_CACHE_DIR", "/unselected/cache")
    monkeypatch.delenv("LC_ALL", raising=False)

    with pytest.raises(subprocess.CalledProcessError) as refused:
        shadow.execute(root, work, TESTED)

    assert refused.value is failure
    runtime.sync_locked_workspace.assert_called_once_with(
        candidate,
        candidate / shadow.PRODUCT,
        "3.13.9",
        environment={
            "PATH": "selected-bin",
            "LANG": "fixture language",
            "UV_PYTHON_INSTALL_DIR": "/fixture/python",
            "HOME": str(work / "home"),
            "TMPDIR": str(work / "temp"),
            "PYTHONDONTWRITEBYTECODE": "1",
            "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
            "UV_PROJECT_ENVIRONMENT": str(work / "venv"),
        },
    )
    collection.assert_not_called()


def test_shadow_uses_selected_pytest_with_original_output_policy(
    monkeypatch, tmp_path, capsys
):
    root = tmp_path / "trusted"
    checkout = tmp_path / "candidate"
    receipts = tmp_path / "receipts"
    receipts.mkdir()
    python = tmp_path / "venv/bin/python"
    expected = {"collected": ["test_x"]}
    for name in ("trusted", "selected"):
        (receipts / f"{name}.json").write_text(json.dumps(expected))
    child = Mock(returncode=0, stdout=b"pytest output\n")
    runtime = Mock()
    runtime.return_value.run.return_value = child
    runtime.return_value.collect.return_value = child
    monkeypatch.setattr(shadow, "PytestRuntime", runtime)

    for name, collecting in (("trusted", True), ("selected", False)):
        assert (
            shadow.collect_or_execute(
                root,
                checkout,
                receipts,
                python,
                {"CI": "true"},
                name,
                ("test_x",),
                collect=collecting,
            )
            == expected
        )
        selected = (
            runtime.return_value.collect if collecting else runtime.return_value.run
        )
        selected.assert_called_once_with(
            ("test_x",),
            receipts / f"{name}.json",
            options=PytestOptions(
                fixtures=tmp_path / "fixtures" / name,
                traceback="long",
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            ),
            environment={
                "CI": "true",
                "PYTHONPATH": f"{root / 'tools/ci'}:{checkout / shadow.PRODUCT / 'src'}",
                "AITM_CI_CHILD_EVIDENCE": "1",
            },
        )
        assert ("pytest output" in capsys.readouterr().out) is (not collecting)
    runtime.assert_has_calls(
        [
            call(
                root=checkout,
                observer="pytest_evidence",
                config=checkout / shadow.PRODUCT / "pyproject.toml",
                cwd=checkout,
                executable=python,
            ),
        ]
        * 2,
        any_order=True,
    )
    assert child.check_returncode.call_count == 2

    child.returncode = 9
    child.check_returncode.side_effect = subprocess.CalledProcessError(9, ("pytest",))
    with pytest.raises(subprocess.CalledProcessError, match="9"):
        shadow.collect_or_execute(
            root,
            checkout,
            receipts,
            python,
            {},
            "failed",
            ("test_x",),
            collect=True,
        )
    assert "pytest output" in capsys.readouterr().out


def change(status, path, old="100644", new="100644"):
    return f":{old} {new} {BASE} {HEAD} {status}\0{path}\0".encode()


def test_fast_path_only_accepts_regular_markdown_edits_and_additions():
    assert classify_diff(change("M", "docs/ci.md")) == ("docs/ci.md",)
    assert classify_diff(change("A", "docs/guide/quick-start.md", "000000")) == (
        "docs/guide/quick-start.md",
    )
    for raw in (
        b"",
        change("M", "README.md"),
        change("M", "docs/a.md", new="120000"),
        change("M", "docs/run.py"),
        change("M", "packages/aitm-usage/tests/test_service.py"),
        change("D", "docs/ci.md", new="000000"),
        change("M", "docs/../README.md"),
        b"truncated\0",
    ):
        assert classify_diff(raw) == ()


def test_review_binds_all_exact_git_identities_and_digest():
    import hashlib

    review = f"**Verdict: ACCEPTED.** {BASE} {HEAD} {TESTED} {TREE} [PR](https://github.com/kburson/aitm/pull/5)".encode()
    admission = {
        "schema": "aitm.fast-story-admission/v1",
        "pr": 5,
        "base": BASE,
        "head": HEAD,
        "tested": TESTED,
        "tree": TREE,
        "review_sha256": hashlib.sha256(review).hexdigest(),
    }
    assert reviewed_tuple(admission, review)["pr"] == 5
    with pytest.raises(Hold, match="review"):
        reviewed_tuple(admission, review + b"tampered")
    with pytest.raises(Hold, match="review"):
        reviewed_tuple({**admission, "head": "5" * 40}, review)
    with pytest.raises(Hold, match="review"):
        reviewed_tuple({**admission, "pr": 6}, review)
    with pytest.raises(Hold, match="admission"):
        reviewed_tuple({**admission, "pr": True}, review)

    raw = json.dumps(admission, indent=2).encode() + b"\n"
    signature = b"exact detached signature\n"
    data = {BASE: raw, HEAD: signature, TESTED: review}
    github = Mock(
        document=Mock(
            return_value={
                "protected": True,
                "name": "planning",
                "commit": {"sha": TREE},
            }
        ),
        git_commit=Mock(return_value={"tree": {"sha": TREE}}),
        git_tree_entries=Mock(
            return_value={
                f"{shadow.PLAN}/{name}": {"mode": "100644", "type": "blob", "sha": oid}
                for name, oid in zip(
                    (
                        "shadow-admission.json",
                        "shadow-admission.json.sig",
                        "shadow-admission-review.md",
                    ),
                    data,
                    strict=True,
                )
            }
        ),
        git_blob=Mock(side_effect=data.__getitem__),
    )
    verifier = Mock()
    verifier.verify.return_value = True
    assert shadow.admission_from_planning(
        github, TREE, verifier=verifier
    ) == reviewed_tuple(admission, review)
    verifier.verify.assert_called_once_with(
        raw,
        signature,
        principal=shadow.PRINCIPAL,
        signer=shadow.SIGNER,
        namespace=shadow.NAMESPACE,
    )
    assert github.git_blob.call_args_list == [call(BASE), call(HEAD), call(TESTED)]

    github.git_blob.reset_mock()
    verifier.verify.return_value = False
    with pytest.raises(Hold, match="^independent admission signature is invalid$"):
        shadow.admission_from_planning(github, TREE, verifier=verifier)
    assert github.git_blob.call_args_list == [call(BASE), call(HEAD)]

    unavailable = OSError("fixture signature verifier unavailable")
    verifier.verify.side_effect = unavailable
    with pytest.raises(OSError) as failure:
        shadow.admission_from_planning(github, TREE, verifier=verifier)
    assert failure.value is unavailable


def test_exact_outcomes_require_all_phases_and_required_children():
    node = "x.py::test_x"
    document = {
        "collected": [node],
        "schema": "aitm.pytest-evidence/v1",
        "deselected": [],
        "exit_code": 0,
        "reports": [
            {"nodeid": node, "when": phase, "outcome": "passed", "wasxfail": False}
            for phase in ("setup", "call", "teardown")
        ],
        "children": [{"label": "cli-help", "pid": 123, "returncode": 0}],
    }
    assert phase_evidence(document, [node], ["cli-help"]) == {node: "passed"}
    with pytest.raises(Hold, match="outcomes"):
        phase_evidence(
            {**document, "reports": document["reports"][1:]}, [node], ["cli-help"]
        )
    with pytest.raises(Hold, match="children"):
        phase_evidence({**document, "children": []}, [node], ["cli-help"])
    with pytest.raises(Hold, match="inventory"):
        phase_evidence(document, [node, "x.py::test_missing"], ["cli-help"])


def test_signature_must_bind_exact_manifest_and_designated_issuer(tmp_path):
    import subprocess

    key = tmp_path / "key"
    wrong = tmp_path / "wrong"
    for path in (key, wrong):
        subprocess.run(
            ["/usr/bin/ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(path)],
            check=True,
        )
    raw = b'{"review_sha256":"accepted fixture"}\n'
    manifest = tmp_path / "manifest"
    manifest.write_bytes(raw)
    subprocess.run(
        [
            "/usr/bin/ssh-keygen",
            "-Y",
            "sign",
            "-f",
            str(key),
            "-n",
            "aitm-fast-story-admission",
            str(manifest),
        ],
        check=True,
        capture_output=True,
    )
    signature = manifest.with_suffix(".sig").read_bytes()
    verifier = shadow.NativeSSHSignatureVerifier()
    authority = {
        "principal": "fixture-issuer",
        "signer": key.with_suffix(".pub").read_text(),
        "namespace": "aitm-fast-story-admission",
    }
    assert verifier.verify(raw, signature, **authority) is True
    assert verifier.verify(raw + b" ", signature, **authority) is False
    assert (
        verifier.verify(
            raw,
            signature,
            **{**authority, "signer": wrong.with_suffix(".pub").read_text()},
        )
        is False
    )


def test_checkout_refuses_case_alias_or_wrong_content(tmp_path):
    filesystem = shadow.FastShadowWorkspaceFilesystem()
    filesystem.prepare(tmp_path)
    checkout = tmp_path / "source"
    assert sorted(path.name for path in tmp_path.iterdir()) == [
        "fixtures",
        "home",
        "receipts",
        "source",
        "temp",
    ]
    with pytest.raises(FileExistsError):
        filesystem.prepare(tmp_path)

    payload = BytesIO()
    with tarfile.open(fileobj=payload, mode="w") as archive:
        file = tarfile.TarInfo("docs/Guide.md")
        file.size = 3
        file.mode = 0o755
        archive.addfile(file, BytesIO(b"old"))
        link = tarfile.TarInfo("docs/alias")
        link.type = tarfile.SYMTYPE
        link.linkname = "Guide.md"
        archive.addfile(link)
    filesystem.materialize(checkout, payload.getvalue())

    expected = (
        f"100755 blob {sha1(b'blob 3\0old').hexdigest()}\tdocs/Guide.md\0"
        f"120000 blob {sha1(b'blob 8\0Guide.md').hexdigest()}\tdocs/alias\0"
    ).encode()
    shadow.verify_checkout(checkout, expected)
    with pytest.raises(Hold, match="archive"):
        shadow.verify_checkout(checkout, expected.replace(b"Guide.md\0", b"guide.md\0"))
    with pytest.raises(Hold, match="archive"):
        shadow.verify_checkout(
            checkout,
            expected.replace(sha1(b"blob 3\0old").hexdigest().encode(), b"0" * 40),
        )
    guide, alias = list(filesystem.digest_entries(checkout))
    assert (guide.name, stat.S_IMODE(guide.mode), guide.content) == (
        b"docs/Guide.md",
        0o755,
        b"old",
    )
    assert (alias.name, stat.S_ISLNK(alias.mode), alias.content) == (
        b"docs/alias",
        True,
        b"Guide.md",
    )

    os.mkfifo(checkout / "special")
    with pytest.raises(Hold, match="nonregular"):
        shadow.verify_checkout(checkout, expected)

    payload = BytesIO()
    with tarfile.open(fileobj=payload, mode="w") as archive:
        special = tarfile.TarInfo("unsafe")
        special.type = tarfile.FIFOTYPE
        archive.addfile(special)
    with pytest.raises(tarfile.SpecialFileError):
        filesystem.materialize(checkout, payload.getvalue())
    assert not (checkout / "unsafe").exists()


def test_checkout_comparison_and_source_digest_use_selected_workspace_entries(
    tmp_path, monkeypatch
):
    good = sha1(b"blob 3\0old").hexdigest()
    wrong = sha1(b"blob 3\0new").hexdigest()
    entry = SimpleNamespace(name=b"docs/Guide.md", mode=0o100644, content=b"old")
    filesystem = Mock()
    filesystem.checkout_entries.side_effect = lambda _: iter((entry,))
    filesystem.digest_entries.side_effect = lambda _: iter((entry,))
    monkeypatch.setattr(shadow, "workspace_filesystem", filesystem)

    shadow.verify_checkout(tmp_path, f"100644 blob {good}\tdocs/Guide.md\0".encode())
    with pytest.raises(Hold, match="archive"):
        shadow.verify_checkout(
            tmp_path, f"100644 blob {good}\tdocs/guide.md\0".encode()
        )
    with pytest.raises(Hold, match="archive"):
        shadow.verify_checkout(
            tmp_path, f"100644 blob {wrong}\tdocs/Guide.md\0".encode()
        )

    digest = shadow.source_digest(tmp_path)
    assert (
        digest
        == sha256(b"docs/Guide.md\0" + b"33188\0" + sha256(b"old").digest()).hexdigest()
    )
    entry.mode = 0o100640
    assert shadow.source_digest(tmp_path) != digest
