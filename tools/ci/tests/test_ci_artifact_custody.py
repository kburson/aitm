"""Exercise Actions custody from credentialless, route-specific responses."""

import hashlib
import json
import os
import runpy
import shlex
import subprocess
import sys
from pathlib import Path
from textwrap import dedent

import pytest
from ci_artifact_custody import (
    ActionsReads,
    Attempt,
    CustodyError,
    pinned_transport,
    provider_timing,
    restored_stamp,
)

from tools.ci import path_map

REPOSITORY = 7
RUN = 800
ATTEMPT = Attempt(RUN, 2)
BODY = b"fixture archive bytes"
DIGEST = hashlib.sha256(BODY).hexdigest()
ARTIFACT = {
    "id": 42,
    "workflow_run": {
        "id": RUN,
        "repository_id": REPOSITORY,
        "head_repository_id": REPOSITORY,
    },
    "name": "aitm-ci-collector-a2",
    "digest": f"sha256:{DIGEST}",
    "expired": False,
    "size_in_bytes": len(BODY),
}


class FixtureTransport:
    def __init__(self, routes):
        self.routes = routes
        self.calls = []

    def rest(self, route, *, max_body=None):
        self.calls.append((route, max_body))
        document = self.routes[route]
        return (
            document if isinstance(document, bytes) else json.dumps(document).encode()
        )

    def rest_pages(self, route, *, repository_id):
        assert repository_id == REPOSITORY
        self.calls.append((route, repository_id))
        return self.routes[route]


@pytest.mark.parametrize(
    "substitution",
    [
        {"id": 43},
        {"workflow_run": ARTIFACT["workflow_run"] | {"id": RUN - 1}},
        {"workflow_run": ARTIFACT["workflow_run"] | {"repository_id": REPOSITORY + 1}},
        {"name": "aitm-ci-collector-a1"},
        {"digest": "sha256:" + "0" * 64},
        {"expired": True},
        {"size_in_bytes": 2**21 + 1},
        {"id": 42.0},
        {"workflow_run": ARTIFACT["workflow_run"] | {"id": float(RUN)}},
        {
            "workflow_run": ARTIFACT["workflow_run"]
            | {"repository_id": float(REPOSITORY)}
        },
    ],
)
def test_collector_authority_refuses_substituted_provider_metadata(substitution):
    transport = FixtureTransport({"actions/artifacts/42": ARTIFACT | substitution})
    with pytest.raises(CustodyError):
        ActionsReads(transport, REPOSITORY).authorize(ATTEMPT, "collector", 42, DIGEST)
    assert transport.calls == [("actions/artifacts/42", None)]


def test_archive_requires_exact_authorized_bytes_and_digest():
    metadata = "actions/artifacts/42"
    archive = f"{metadata}/zip"
    transport = FixtureTransport({metadata: ARTIFACT, archive: BODY})
    reads = ActionsReads(transport, REPOSITORY)
    assert reads.archive(ATTEMPT, "collector", 42, f"sha256:{DIGEST}") == BODY
    assert transport.calls == [(metadata, None), (archive, len(BODY))]
    transport.routes[archive] = b"x" * len(BODY)
    with pytest.raises(CustodyError, match="digest"):
        reads.archive(ATTEMPT, "collector", 42, DIGEST)
    transport.calls.clear()
    for wrong_attempt, wrong_lane in (
        (Attempt(RUN, 1), "collector"),
        (Attempt(RUN + 1, 2), "collector"),
        (ATTEMPT, "python"),
    ):
        with pytest.raises(CustodyError, match="metadata"):
            reads.archive(wrong_attempt, wrong_lane, 42, DIGEST)
    assert transport.calls == [(metadata, None)] * 3
    transport.calls.clear()
    transport.routes[metadata] = ARTIFACT | {
        "workflow_run": ARTIFACT["workflow_run"]
        | {"head_repository_id": REPOSITORY + 1}
    }
    with pytest.raises(CustodyError, match="metadata"):
        reads.archive(ATTEMPT, "collector", 42, DIGEST)
    assert transport.calls == [(metadata, None)]


def test_attempt_timing_binds_attempt_jobs_and_keeps_rerun_queue_unknown():
    run_route = f"actions/runs/{RUN}/attempts/2"
    jobs_route = f"{run_route}/jobs?per_page=100"
    job = {
        "run_id": RUN,
        "run_attempt": 2,
        "name": "python",
        "started_at": "2026-11-10T19:29:28Z",
        "completed_at": "2026-11-10T19:30:28Z",
    }
    transport = FixtureTransport(
        {
            run_route: {"id": RUN, "run_attempt": 2},
            jobs_route: ({"total_count": 1, "jobs": [job]},),
        }
    )
    reads = ActionsReads(transport, REPOSITORY)
    assert provider_timing(reads, ATTEMPT) == {"hosted_seconds": 60, "queue": None}
    job["run_id"] = RUN + 1
    with pytest.raises(CustodyError, match="job.*attempt"):
        provider_timing(reads, ATTEMPT)
    transport.routes[run_route]["id"] = RUN + 2
    with pytest.raises(CustodyError, match="run.*attempt"):
        provider_timing(reads, ATTEMPT)


@pytest.mark.parametrize("invalid", [True, 1.0], ids=["bool", "float"])
@pytest.mark.parametrize(
    "location", ["run-id", "run-attempt", "job-run-id", "job-attempt"]
)
def test_timing_refuses_noninteger_provider_identity(invalid, location):
    attempt = Attempt(1, 1)
    run = {"id": 1, "run_attempt": 1, "created_at": "2026-11-10T19:29:18Z"}
    job = {
        "run_id": 1,
        "run_attempt": 1,
        "name": "python",
        "started_at": "2026-11-10T19:29:28Z",
        "completed_at": "2026-11-10T19:30:28Z",
    }
    target, field = {
        "run-id": (run, "id"),
        "run-attempt": (run, "run_attempt"),
        "job-run-id": (job, "run_id"),
        "job-attempt": (job, "run_attempt"),
    }[location]
    target[field] = invalid
    reads = ActionsReads(
        FixtureTransport(
            {
                attempt.route: run,
                f"{attempt.route}/jobs?per_page=100": (
                    {"total_count": 1, "jobs": [job]},
                ),
            }
        ),
        REPOSITORY,
    )
    with pytest.raises(CustodyError, match="attempt"):
        provider_timing(reads, attempt)


def test_restore_stamp_rejects_a_substituted_workflow_and_finds_the_same_pr():
    prior = RUN - 1
    base, head, workflow = "d" * 40, "e" * 40, "f" * 40
    key = f"pr-12-full-v2-{base}-" + "b" * 64 + "-" + "c" * 64
    repo = {"id": REPOSITORY}
    link = {
        "number": 12,
        "base": {"sha": base, "ref": "trunk", "repo": repo},
        "head": {"ref": "codex/12", "repo": repo},
    }
    paths = {
        f"actions/artifacts?name={key}&per_page=20": {
            "artifacts": [
                {
                    "name": key,
                    "expired": False,
                    "workflow_run": {
                        "id": prior,
                        "repository_id": REPOSITORY,
                        "head_repository_id": REPOSITORY,
                    },
                }
            ]
        },
        f"actions/runs/{prior}": {
            "id": prior,
            "run_attempt": 1,
            "path": ".github/workflows/ci.yml",
            "event": "pull_request",
            "status": "completed",
            "conclusion": "success",
            "head_sha": head,
            "repository": repo,
            "head_repository": repo,
            "pull_requests": [link],
        },
        f"contents/.github/workflows/ci.yml?ref={head}": {"sha": workflow},
        f"actions/runs/{prior}/attempts/1/jobs?per_page=100": (
            {
                "total_count": 2,
                "jobs": [
                    {
                        "run_id": prior,
                        "run_attempt": 1,
                        "name": name,
                        "conclusion": "success",
                        "steps": [{"name": step, "conclusion": "success"}],
                    }
                    for name, step in (
                        ("aitm-ci", "Publish the full-suite stamp"),
                        ("python", "Run the full suite once for this selection"),
                    )
                ],
            },
        ),
    }
    transport = FixtureTransport(paths)
    reads = ActionsReads(transport, REPOSITORY)
    inputs = dict(
        key=key,
        current_run=RUN,
        pull=12,
        base=base,
        target="trunk",
        branch="codex/12",
        workflow=workflow,
    )
    assert restored_stamp(reads, **inputs) == Attempt(prior, 1)
    assert transport.calls[0] == (f"actions/artifacts?name={key}&per_page=20", None)
    run = paths[f"actions/runs/{prior}"]
    run["status"] = "in_progress"
    assert restored_stamp(reads, **inputs) is None
    run["status"] = "completed"
    run["conclusion"] = "failure"
    assert restored_stamp(reads, **inputs) is None
    run["conclusion"] = "success"
    for invalid in (True, 1.0):
        run["run_attempt"] = invalid
        assert restored_stamp(reads, **inputs) is None
    run["run_attempt"] = 1
    run["id"] = float(prior)
    assert restored_stamp(reads, **inputs) is None
    run["id"] = prior
    paths[f"contents/.github/workflows/ci.yml?ref={head}"]["sha"] = "0" * 40
    assert restored_stamp(reads, **inputs) is None


def test_missing_or_substituted_sibling_pin_is_refused_before_loading(tmp_path):
    path = tmp_path / "github_transport.py"
    raw = b"selection = 'reviewed bytes'\n"
    pin = hashlib.sha256(raw).hexdigest()
    with pytest.raises(CustodyError, match="unavailable"):
        pinned_transport(path, pin)
    path.write_bytes(b"raise AssertionError('untrusted bytes executed')\n")
    for wrong in ("", pin):
        with pytest.raises(CustodyError, match="pin"):
            pinned_transport(path, wrong)
    path.write_bytes(raw)
    assert pinned_transport(path, pin).selection == "reviewed bytes"


def test_checkout_free_entry_loads_only_the_pinned_sibling(tmp_path, monkeypatch):
    from ci_artifact_custody import __file__ as entry_path

    package = tmp_path / "pinned"
    package.mkdir()
    entry = package / "ci_artifact_custody.py"
    entry.write_bytes(Path(entry_path).read_bytes())
    transport = package / "github_transport.py"
    raw = f"""import json

class GhTransport:
    def __init__(self, executable, repository, token, *, repository_id):
        assert executable == '/usr/bin/gh'
        assert (repository, token, repository_id) == ('fixture/repository', 'fixture-token', {REPOSITORY})

    def rest(self, route, *, max_body=None):
        assert route == 'actions/artifacts/42'
        return json.dumps({ARTIFACT!r}).encode()
""".encode()
    transport.write_bytes(raw)
    pin = hashlib.sha256(raw).hexdigest()
    (tmp_path / "github_transport.py").write_text(
        "raise AssertionError('ambient sibling executed')"
    )
    monkeypatch.setenv("PYTHONPATH", str(tmp_path))
    child_env = os.environ | {
        "GITHUB_REPOSITORY": "fixture/repository",
        "GH_TOKEN": "fixture-token",
        "GITHUB_REPOSITORY_ID": str(REPOSITORY),
        "GITHUB_RUN_ID": str(RUN),
        "GITHUB_RUN_ATTEMPT": "2",
    }
    command = (
        sys.executable,
        "-I",
        str(entry),
        "--transport-sha256",
        pin,
        "authorize",
        "collector",
        "42",
        DIGEST,
    )
    result = subprocess.run(command, cwd=tmp_path, env=child_env, capture_output=True)
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout) == {"id": 42, "digest": DIGEST, "size": len(BODY)}
    transport.write_bytes(b"raise AssertionError('untrusted sibling executed')")
    refused = subprocess.run(command, cwd=tmp_path, env=child_env, capture_output=True)
    assert refused.returncode == 1 and not refused.stdout
    assert b"custody could not be verified" in refused.stderr


def test_signer_uses_only_independently_pinned_custody_program(tmp_path):
    workflow = Path(__file__).resolve().parents[3] / ".github/workflows/ci.yml"
    source = workflow.read_text(encoding="utf-8")
    signer = source.split("\n  aitm-ci:\n", 1)[1]
    stage = source.split("      - &stage_actions_custody\n", 1)[1].split(
        "\n      - ", 1
    )[0]
    launcher = source.split("  ACTIONS_CUSTODY_EXEC: |\n", 1)[1].split("\n\njobs:", 1)[
        0
    ]
    authorize = signer.split("        id: authorize\n", 1)[1].split("\n      - ", 1)[0]
    command = dedent(authorize.split("        run: |\n", 1)[1])
    assert '/usr/bin/python3 -I -c "$ACTIONS_CUSTODY_EXEC"' in command
    command = command.replace("/usr/bin/python3", shlex.quote(sys.executable), 1)

    assert "actions/checkout@" not in signer
    assert "      - *stage_actions_custody" in signer
    assert "GH_TOKEN" not in stage
    assert "https://raw.githubusercontent.com/kburson/aitm/" in stage
    assert "/usr/bin/sha256sum --check" in stage
    assert (
        "    permissions:\n"
        "      actions: read\n"
        "      contents: read\n"
        "      id-token: write\n"
        "      attestations: write\n" in signer
    )
    assert "artifact-ids: ${{ steps.authorize.outputs.id }}" in signer
    assert "skip-decompress: true" in signer
    assert "digest-mismatch: error" in signer

    entry = tmp_path / "ci_artifact_custody.py"
    raw = Path(__file__).resolve().parents[1].joinpath(entry.name).read_bytes()
    entry.write_bytes(raw)
    transport = tmp_path / "github_transport.py"
    sibling = f"""import json

class GhTransport:
    def __init__(self, executable, repository, token, *, repository_id):
        assert (executable, repository, token, repository_id) == (
            '/usr/bin/gh', 'fixture/repository', 'fixture-token', {REPOSITORY}
        )

    def rest(self, route, *, max_body=None):
        assert route == 'actions/artifacts/42'
        return json.dumps({ARTIFACT!r}).encode()
""".encode()
    transport.write_bytes(sibling)
    output = tmp_path / "outputs"
    env = os.environ | {
        "ACTIONS_CUSTODY_DIR": str(tmp_path),
        "ACTIONS_CUSTODY_EXEC": dedent(launcher),
        "ACTIONS_CUSTODY_SHA256": hashlib.sha256(raw).hexdigest(),
        "ACTIONS_TRANSPORT_SHA256": hashlib.sha256(sibling).hexdigest(),
        "COLLECTOR_ID": "42",
        "COLLECTOR_DIGEST": DIGEST,
        "GITHUB_OUTPUT": str(output),
        "GITHUB_REPOSITORY": "fixture/repository",
        "GH_TOKEN": "fixture-token",
        "GITHUB_REPOSITORY_ID": str(REPOSITORY),
        "GITHUB_RUN_ID": str(RUN),
        "GITHUB_RUN_ATTEMPT": "2",
    }
    command = ("bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", command)

    def invoke():
        return subprocess.run(
            command, env=env, cwd=tmp_path, capture_output=True, timeout=10
        )

    result = invoke()
    assert result.returncode == 0, result.stderr
    expected = f"id=42\ndigest={DIGEST}\n"
    assert output.read_text() == expected
    transport.unlink()
    refused = invoke()
    assert refused.returncode != 0
    assert b"custody could not be verified" in refused.stderr
    assert output.read_text() == expected
    entry.write_bytes(b"raise AssertionError('substituted entry executed')\n")
    refused = invoke()
    assert refused.returncode != 0
    assert b"trusted Actions custody pin disagrees" in refused.stderr
    assert output.read_text() == expected
    entry.write_bytes(raw)
    env.pop("ACTIONS_CUSTODY_SHA256")
    refused = invoke()
    assert refused.returncode != 0
    assert b"trusted Actions custody pin disagrees" in refused.stderr
    assert output.read_text() == expected


def test_collector_binds_the_exact_control_facts_from_the_pinned_adapter(
    tmp_path, monkeypatch, capsys
):
    checkout = Path(__file__).resolve().parents[3]
    workflow = checkout.joinpath(".github/workflows/ci.yml").read_text(encoding="utf-8")
    collector = workflow.split("\n  collect-evidence:\n", 1)[1].split(
        "\n  aitm-ci:\n", 1
    )[0]
    step = collector.split("        id: git-facts\n", 1)[1].split("\n      - ", 1)[0]
    assert (
        collector.index("id: collector-bootstrap")
        < collector.index('test "$CHECKED_OUT" = "$CI_BOOTSTRAP_REVISION"')
        < collector.index("ref: ${{ github.sha }}")
        < collector.index("        id: git-facts")
        < collector.index("        id: custody")
    )
    staging = collector.split(
        "      - name: Check out the independently pinned collector bootstrap", 1
    )[1].split("        id: git-facts", 1)[0]
    assert staging.count("if: github.event_name == 'pull_request'") == 2
    assert "ref: ${{ env.CI_BOOTSTRAP_REVISION }}" in staging
    assert "persist-credentials: false" in staging
    assert "if: github.event_name == 'pull_request'" in step
    assert (
        '/usr/bin/env -i /usr/bin/python3 -I -S - "$RUNNER_TEMP/aitm-ci-bootstrap" "$GITHUB_SHA"'
        in step
    )
    script = dedent(step.split("<<'PY'\n", 1)[1].split("\n          PY\n", 1)[0])

    tested = "a" * 40
    tree = "b" * 40
    controls = {
        "policy": "tools/ci/policy.json",
        "workflow": ".github/workflows/ci.yml",
        "observer": "tools/ci/pytest_evidence.py",
        "gate": "tools/ci/python_gate.py",
        "verifier": "tools/ci/verify_pr.py",
        "lock": "packages/aitm-usage/uv.lock",
    }
    object_ids = dict(
        zip(
            controls,
            ("c" * 40, "d" * 40, "e" * 40, "f" * 40, "1" * 40, "2" * 40),
            strict=True,
        )
    )
    entries = tuple(
        path_map.GitTreeEntry(
            path.encode(),
            "100755" if name == "verifier" else "100644",
            "blob",
            object_ids[name],
        )
        for name, path in controls.items()
    )
    current = tested
    observed = entries

    class Git:
        def __init__(self, root):
            assert root == tmp_path

        def head(self):
            return current

        def tree(self, revision):
            assert revision == tested
            return tree

        def entries(self, revision, *paths, maximum):
            assert revision == tested
            assert set(paths) == set(controls.values())
            assert maximum == 4096
            return observed

    def load_trusted_module(location):
        assert location == "/independent/bootstrap/tools/ci/path_map.py"
        return {"TrustedGit": Git}

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(runpy, "run_path", load_trusted_module)
    monkeypatch.setattr(sys, "argv", ["-", "/independent/bootstrap", tested])

    def run():
        exec(compile(script, "ci.yml:git-facts", "exec"), {})
        return json.loads(capsys.readouterr().out)

    assert run() == {"tree": tree, "controls": object_ids}
    current = "c" * 40
    with pytest.raises(SystemExit, match="checkout"):
        run()
    current = tested
    unsafe = (
        path_map.GitTreeEntry(entries[0].path, "120000", "blob", entries[0].object_id),
        path_map.GitTreeEntry(
            entries[0].path, "160000", "commit", entries[0].object_id
        ),
        path_map.GitTreeEntry(
            entries[0].path + b"/child", "100644", "blob", entries[0].object_id
        ),
        entries[1],
    )
    for alternative in (*((entry, *entries[1:]) for entry in unsafe), entries[1:]):
        observed = alternative
        with pytest.raises(SystemExit, match="control"):
            run()
        assert capsys.readouterr().out == ""
