import json
import os
import stat
import subprocess
import sys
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
    python = tmp_path / "venv/bin/python"
    expected = {"collected": ["test_x"]}
    filesystem = Mock()
    monkeypatch.setattr(shadow, "evidence_filesystem", filesystem)
    child = Mock(returncode=0, stdout=b"pytest output\n")

    def read_receipt(path):
        assert (
            child.check_returncode.call_count
            == {"trusted.json": 1, "selected.json": 2}[path.name]
        )
        return json.dumps(expected).encode()

    filesystem.read.side_effect = read_receipt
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
    assert filesystem.read.call_args_list == [
        call(receipts / "trusted.json"),
        call(receipts / "selected.json"),
    ]


def test_shadow_reads_mandatory_policy_from_trusted_root(tmp_path, monkeypatch):
    trusted = tmp_path / "trusted"
    work = tmp_path / "workspace"
    required = "fixture::test_required"
    collection = {
        "schema": "aitm.pytest-evidence/v1",
        "exit_code": 0,
        "collected": [required, shadow.CLI, "fixture::test_unselected"],
        "deselected": [],
        "reports": [],
        "children": [],
    }
    filesystem = Mock()
    filesystem.read.return_value = json.dumps(
        {"required_tests": [required], "required_children": ["fixture-proof"]}
    ).encode()
    phases = Mock(return_value={"fixture": "verified"})
    launch = Mock(return_value=collection)
    monkeypatch.setattr(shadow, "evidence_filesystem", filesystem)
    monkeypatch.setattr(shadow, "workspace_filesystem", Mock())
    monkeypatch.setattr(shadow, "TrustedGit", Mock())
    monkeypatch.setattr(shadow, "verify_checkout", Mock())
    monkeypatch.setattr(shadow, "source_digest", Mock())
    monkeypatch.setattr(shadow.subprocess, "run", Mock())
    monkeypatch.setattr(shadow, "collect_or_execute", launch)
    monkeypatch.setattr(shadow, "phase_evidence", phases)

    result = shadow.execute(trusted, work, TESTED)

    filesystem.read.assert_called_once_with(trusted / "tools/ci/policy.json")
    assert result["selected"] == [required, shadow.CLI]
    phases.assert_called_once_with(
        collection, [required, shadow.CLI], ["fixture-proof"]
    )


def test_shadow_writes_exact_json_receipt(tmp_path, monkeypatch):
    receipt = tmp_path / "receipt.json"
    filesystem = shadow.FastShadowEvidenceFilesystem()
    selected = Mock(wraps=filesystem)
    monkeypatch.setattr(shadow, "evidence_filesystem", selected)
    monkeypatch.setattr(sys, "argv", ["shadow", BASE, str(tmp_path), str(receipt)])
    monkeypatch.setattr(shadow, "EvidenceGitHub", Mock())
    monkeypatch.setattr(
        shadow,
        "run",
        Mock(return_value={"subject": {"pr": 5}, "unicode": "é", "mode": "selected"}),
    )

    shadow.main()

    selected.write_receipt.assert_called_once()
    assert filesystem.read(receipt) == (
        b'{\n  "mode": "selected",\n  "subject": {\n    "pr": 5\n  },'
        b'\n  "unicode": "\\u00e9"\n}\n'
    )


def test_shadow_fetches_after_admission_and_refuses_mismatched_evidence(
    tmp_path, monkeypatch
):
    subject = {"pr": 5, "base": BASE, "head": HEAD, "tested": TESTED, "tree": TREE}
    admission = Mock(return_value=subject)
    live = Mock()
    fetcher = Mock()
    reader = Mock()
    reader.head.return_value = BASE
    reader.fetched_commit.return_value = HEAD
    steps = Mock()
    steps.attach_mock(admission, "admit")
    steps.attach_mock(live, "live")
    steps.attach_mock(fetcher, "fetcher")
    steps.attach_mock(reader, "reader")
    monkeypatch.setattr(shadow, "admission_from_planning", admission)
    monkeypatch.setattr(shadow, "verify_live_subject", live)
    monkeypatch.setattr(shadow, "merge_fetch", fetcher)
    monkeypatch.setattr(shadow, "TrustedGit", Mock(return_value=reader))
    monkeypatch.setattr(
        shadow.subprocess,
        "check_output",
        Mock(side_effect=AssertionError("fetch bypass")),
    )
    for key, value in {
        "GITHUB_REPOSITORY": shadow.REPO,
        "GITHUB_REF": f"refs/heads/{shadow.TARGET}",
        "GITHUB_EVENT_NAME": "workflow_dispatch",
        "GITHUB_WORKFLOW_REF": f"{shadow.REPO}/{shadow.PATH}@refs/heads/{shadow.TARGET}",
        "GITHUB_SHA": BASE,
        "GITHUB_WORKFLOW_SHA": BASE,
    }.items():
        monkeypatch.setenv(key, value)
    github = object()
    verifier = object()

    with pytest.raises(Hold, match="synthetic tested commit"):
        shadow.run(github, tmp_path, tmp_path / "work", BASE, verifier=verifier)

    assert steps.mock_calls == [
        call.admit(github, BASE, verifier=verifier),
        call.live(github, subject),
        call.reader.head(),
        call.fetcher.fetch_merge(tmp_path, 5),
        call.reader.fetched_commit(),
    ]


def test_shadow_fetches_only_exact_file_merge_ref_without_tags(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_ALLOW_PROTOCOL", "file")
    for key in (
        "GIT_DIR",
        "GIT_WORK_TREE",
        "GIT_CONFIG_COUNT",
        "GIT_CONFIG_PARAMETERS",
    ):
        monkeypatch.delenv(key, raising=False)

    def setup_git(*args):
        return subprocess.run(["git", *args], capture_output=True, check=True).stdout

    upstream = tmp_path / "file remote"
    local = tmp_path / "controller"
    for root in (upstream, local):
        setup_git("init", "--quiet", "-b", "trunk", str(root))
    setup_git(
        "-C",
        str(upstream),
        "-c",
        "user.name=Fetch fixture",
        "-c",
        "user.email=fixture@example.invalid",
        "commit",
        "--quiet",
        "--allow-empty",
        "-m",
        "Inert Git identity",
    )
    metadata = upstream / ".git"
    expected = (metadata / "refs/heads/trunk").read_text().strip()
    pull = metadata / "refs/pull/5/merge"
    pull.parent.mkdir(parents=True)
    pull.write_text(expected + "\n")
    (metadata / "refs/tags/omitted").write_text(expected + "\n")
    with (local / ".git/config").open("a", encoding="utf-8") as config:
        config.write(
            f'[remote "origin"]\n\turl = {upstream.as_uri()}\n'
            "\tfetch = +refs/heads/*:refs/remotes/origin/*\n"
            "[maintenance]\n\tauto = false\n"
        )

    launch = Mock(wraps=subprocess.check_output)
    monkeypatch.setattr(subprocess, "check_output", launch)
    shadow.FastShadowMergeFetch().fetch_merge(local, 5)

    launch.assert_called_once_with(
        ["git", "-C", str(local), "fetch", "--no-tags", "origin", "refs/pull/5/merge"]
    )
    assert shadow.TrustedGit(local).fetched_commit() == expected
    row = (local / ".git/FETCH_HEAD").read_bytes().splitlines()
    assert len(row) == 1
    assert row[0].startswith(expected.encode() + b"\t\t")
    assert b"refs/pull/5/merge" in row[0]
    assert not list((local / ".git/refs/tags").iterdir())
    assert not (local / ".git/refs/remotes/origin").exists()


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
