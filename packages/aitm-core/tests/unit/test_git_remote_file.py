"""Exercise literal file-authority handling without launching Git."""

from subprocess import CompletedProcess

import pytest

from aitm_core.store.objects import GitRuntime, GitRuntimeProfile
from aitm_core.store.remote import (
    ExactRemoteRef,
    GitRemoteAdapter,
    LeasedPushStatus,
    RemoteRefFailure,
)
from tests.support.c07 import PLANNING


def _ref_frame(name: bytes) -> bytes:
    payload = b"a" * 40 + b" " + name + b"\n"
    return f"{len(payload) + 4:04x}".encode() + payload


@pytest.mark.parametrize(
    ("reply", "code", "expected"),
    [
        (_ref_frame(b"refs/heads/records"), 0, RemoteRefFailure.INVALID),
        (b"0000", 0, RemoteRefFailure.MISSING),
        (
            _ref_frame(b"refs/heads/records-other") + b"0000",
            0,
            RemoteRefFailure.MISSING,
        ),
        (
            2 * _ref_frame(b"refs/heads/records") + b"0000",
            0,
            RemoteRefFailure.INVALID,
        ),
        (b"0000trailing", 0, RemoteRefFailure.INVALID),
        (b"0000", 1, RemoteRefFailure.UNAVAILABLE),
        (_ref_frame(b"refs/heads/records") + b"0000", 0, "a" * 40),
    ],
)
def test_literal_file_readback_uses_one_exact_advertised_pin(
    tmp_path, monkeypatch, reply, code, expected
):
    monkeypatch.delenv("GIT_ALLOW_PROTOCOL", raising=False)
    endpoint = tmp_path / "selected repository.git"
    root = tmp_path / "source"
    profile = GitRuntimeProfile(
        executable=tmp_path / "selected-git", environment={"GIT_ALLOW_PROTOCOL": "file"}
    )

    def advertise(self, checkout, command, *args, data, protocol):
        assert self.profile is profile
        assert checkout == root
        assert command == "upload-pack"
        assert args == ("--stateless-rpc", "--strict", str(endpoint))
        assert protocol == "version=2"
        assert (
            data == b"0014command=ls-refs\n00010022ref-prefix refs/heads/records\n0000"
        )
        return CompletedProcess([command, *args], code, reply, b"")

    monkeypatch.setattr(GitRuntime, "run_in_repository", advertise)
    transport = GitRemoteAdapter.for_literal_checkout(
        root, PLANNING, oid_length=40, profile=profile
    )
    if isinstance(expected, RemoteRefFailure):
        assert transport.observe_ref(endpoint, PLANNING) is expected
    else:
        assert transport.observe_ref(endpoint, PLANNING) == ExactRemoteRef(
            endpoint, PLANNING, expected
        )


@pytest.mark.parametrize("environment", [{}, {"GIT_ALLOW_PROTOCOL": "https:ssh"}])
def test_literal_file_operations_require_selected_protocol_allowlist(
    tmp_path, monkeypatch, environment
):
    endpoint = tmp_path / "selected repository.git"
    profile = GitRuntimeProfile(
        environment=environment,
        file_remotes={"origin": endpoint},
    )

    def forbidden(*args, **kwargs):
        pytest.fail("file transport started when the selected profile forbids it")

    monkeypatch.setattr(GitRuntime, "run_in_repository", forbidden)
    transport = GitRemoteAdapter.for_literal_checkout(
        tmp_path, PLANNING, oid_length=40, profile=profile
    )
    assert transport.observe_ref("origin", PLANNING) is RemoteRefFailure.UNAVAILABLE
    assert (
        transport.push_with_lease("origin", "a" * 40, "b" * 40)
        is LeasedPushStatus.UNCONFIRMED
    )
    assert not transport.fetch_candidate(
        ExactRemoteRef(endpoint, PLANNING, "a" * 40),
        "refs/aitm/candidates/file-witness",
    )


@pytest.mark.parametrize(
    ("route_output", "route_code", "remote_output", "expected"),
    [
        (b"", 1, b"", RemoteRefFailure.ROUTE_UNAVAILABLE),
        (b"remote-one\nremote-two\n", 0, b"", RemoteRefFailure.ROUTE_UNAVAILABLE),
        (b"remote\n", 0, b"invalid\trefs/heads/other\n", RemoteRefFailure.INVALID),
        (b"remote\n", 0, b"not-an-oid\trefs/heads/records\n", RemoteRefFailure.INVALID),
    ],
)
def test_configured_remote_requires_one_literal_url_and_exact_named_ref(
    tmp_path, monkeypatch, route_output, route_code, remote_output, expected
):
    transport = GitRemoteAdapter.for_literal_checkout(
        tmp_path, PLANNING, oid_length=40, profile=GitRuntimeProfile()
    )
    requests = []

    def run(runtime, checkout, command, *args):
        assert checkout == tmp_path
        requests.append((command, *args))
        if command == "remote":
            return CompletedProcess(command, route_code, stdout=route_output)
        assert command == "ls-remote"
        return CompletedProcess(command, 0, stdout=remote_output)

    monkeypatch.setattr(GitRuntime, "run_in_repository", run)
    assert transport.observe_ref("origin", PLANNING) is expected
    assert requests == [("remote", "get-url", "--", "origin")] + (
        [("ls-remote", "--refs", "--exit-code", "--", "remote", PLANNING)]
        if expected == RemoteRefFailure.INVALID
        else []
    )


@pytest.mark.parametrize("failed", [False, True])
def test_configured_dynamic_route_validates_ref_using_selected_checkout(
    tmp_path, monkeypatch, failed
):
    from aitm_core.store.objects import GitCommandError

    transport = GitRemoteAdapter.for_literal_checkout(
        tmp_path, PLANNING, oid_length=40, profile=GitRuntimeProfile()
    )
    requests = []

    def run(runtime, checkout, command, *args):
        assert checkout == tmp_path
        requests.append((command, *args))
        if command == "check-ref-format":
            return CompletedProcess(
                command, int(failed), stdout=b"", stderr=b"bad name"
            )
        return CompletedProcess(command, 1, stdout=b"")

    monkeypatch.setattr(GitRuntime, "run_in_repository", run)
    if failed:
        with pytest.raises(GitCommandError, match="check-ref-format"):
            transport.observe_ref("org/peer", PLANNING)
        assert len(requests) == 1
    else:
        assert (
            transport.observe_ref("org/peer", PLANNING)
            is RemoteRefFailure.ROUTE_UNAVAILABLE
        )
        assert requests[1] == ("remote", "get-url", "--", "org/peer")
    assert requests[0] == ("check-ref-format", "refs/remotes/org/peer/HEAD")


def test_absolute_file_push_applies_explicit_push_url_and_exact_lease(
    tmp_path, monkeypatch
):
    from types import SimpleNamespace

    from aitm_core.store import remote

    endpoint = tmp_path / "selected target.git"
    profile = GitRuntimeProfile(environment={"GIT_ALLOW_PROTOCOL": "file"})
    transport = GitRemoteAdapter.for_literal_checkout(
        tmp_path, PLANNING, oid_length=40, profile=profile
    )
    monkeypatch.setattr(remote, "uuid4", lambda: SimpleNamespace(hex="fixed"))
    head = "f" * 40
    used = []

    def run(runtime, checkout, *args):
        assert checkout == tmp_path
        used.append(args)
        return CompletedProcess(
            args, 0, stdout=f"*\t{head}:{PLANNING}\t[new branch]\n".encode()
        )

    monkeypatch.setattr(GitRuntime, "run_in_repository", run)
    assert transport.push_literal(endpoint, head, None) is LeasedPushStatus.ACKNOWLEDGED
    assert used == [
        (
            "-c",
            "remote.aitm-file-fixed.url=aitm-file-fixed",
            "-c",
            "remote.aitm-file-fixed.pushurl=aitm-file-fixed",
            "-c",
            f"url.{endpoint.as_uri()}.insteadOf=aitm-file-fixed",
            "push",
            "--porcelain",
            f"--force-with-lease={PLANNING}:",
            "--",
            "aitm-file-fixed",
            f"{head}:{PLANNING}",
        )
    ]


@pytest.mark.parametrize("operation", ["read", "push"])
def test_relative_file_endpoint_is_rejected_before_transport(tmp_path, operation):
    from pathlib import Path

    profile = GitRuntimeProfile(environment={"GIT_ALLOW_PROTOCOL": "file"})
    transport = GitRemoteAdapter.for_literal_checkout(
        tmp_path, PLANNING, oid_length=40, profile=profile
    )
    with pytest.raises(ValueError, match="literal absolute Git endpoint"):
        if operation == "read":
            transport.readback(Path("relative.git"), PLANNING)
        else:
            transport.push_literal(Path("relative.git"), "a" * 40, None)


@pytest.mark.parametrize(
    ("relative", "oid_length", "reason"),
    [(True, 40, "absolute checkout"), (False, 32, "unsupported Git object format")],
)
def test_literal_checkout_requires_absolute_root_and_complete_supported_identity(
    tmp_path, relative, oid_length, reason
):
    from pathlib import Path

    root = Path("checkout") if relative else tmp_path
    with pytest.raises(ValueError, match=reason):
        GitRemoteAdapter.for_literal_checkout(
            root, PLANNING, oid_length=oid_length, profile=GitRuntimeProfile()
        )


@pytest.mark.parametrize(
    ("failed_operation", "expected"),
    [
        ("symbolic-ref", "symbolic-ref"),
        ("rev-parse", "rev-parse"),
        ("for-each-ref", "for-each-ref"),
        (None, None),
    ],
)
def test_candidate_ref_errors_remain_visible_during_observation_and_cleanup(
    tmp_path, monkeypatch, failed_operation, expected
):
    from aitm_core.store.objects import GitCommandError

    transport = GitRemoteAdapter.for_literal_checkout(
        tmp_path, PLANNING, oid_length=40, profile=GitRuntimeProfile()
    )
    candidate = "refs/aitm/candidates/fixture"
    requests = []

    def run(runtime, checkout, command, *args):
        assert checkout == tmp_path
        operation = args[3] if command == "-c" else command
        requests.append(operation)
        code = (
            128
            if command == failed_operation
            else int(command in ("symbolic-ref", "rev-parse"))
        )
        return CompletedProcess(command, code, stdout=b"", stderr=b"read failed")

    monkeypatch.setattr(GitRuntime, "run_in_repository", run)
    if failed_operation == "for-each-ref":
        pin = ExactRemoteRef("fixture-remote", PLANNING, "a" * 40)
        with pytest.raises(GitCommandError, match=expected):
            transport.fetch_candidate(pin, candidate)
        assert requests == ["fetch", "for-each-ref"]
    elif failed_operation is not None:
        with pytest.raises(GitCommandError, match=expected):
            transport.release_candidate(candidate)
        assert requests[-1] == failed_operation
    else:
        transport.release_candidate(candidate)
        assert requests == ["symbolic-ref", "rev-parse"]


def test_candidate_fetch_refuses_a_non_private_destination(tmp_path):
    transport = GitRemoteAdapter.for_literal_checkout(
        tmp_path, PLANNING, oid_length=40, profile=GitRuntimeProfile()
    )
    pin = ExactRemoteRef("fixture-remote", PLANNING, "a" * 40)
    with pytest.raises(ValueError, match="private refresh candidate ref"):
        transport.fetch_candidate(pin, PLANNING)


@pytest.mark.parametrize(
    ("observation", "symbolic_code", "outcome"),
    [
        ("exact", None, "revision"),
        ("symbolic", None, "symbolic"),
        ("child", 1, "missing"),
        ("empty", 1, "missing"),
        ("empty", 0, "symbolic"),
        ("empty", 128, "native error"),
        ("ambiguous", None, "native error"),
        ("unrelated", None, "native error"),
        ("invalid-oid", None, "native error"),
    ],
)
def test_literal_direct_ref_requires_a_single_exact_enumerated_row(
    observation, symbolic_code, outcome, tmp_path
):
    from unittest.mock import Mock

    from aitm_core.store import remote
    from aitm_core.store.git_backend import ValidationRejected
    from aitm_core.store.objects import GitCommandError

    name = "refs/heads/résultats"
    oid = "a" * 40

    def row(ref, revision=oid, symbolic=""):
        return f"{ref}\0{revision}\0{symbolic}\n".encode("utf-8")

    exact = row(name)
    reply = {
        "exact": exact,
        "symbolic": row(name, symbolic="refs/heads/source"),
        "child": row(f"{name}/child"),
        "empty": b"",
        "ambiguous": exact * 2,
        "unrelated": row(f"{name}-other"),
        "invalid-oid": row(name, "abc"),
    }[observation]
    repository = Mock()
    checkout = GitRemoteAdapter.for_literal_checkout(
        tmp_path, PLANNING, oid_length=40, profile=GitRuntimeProfile()
    ).repository
    repository._oid.side_effect = checkout._oid
    commands = []

    def selected_git(command, *args):
        commands.append(command)
        assert args[-1] == name
        if command == "for-each-ref":
            return CompletedProcess(command, 0, reply, b"")
        assert command == "symbolic-ref" and symbolic_code is not None
        return CompletedProcess(command, symbolic_code, b"", b"native failure")

    repository._run.side_effect = selected_git
    match outcome:
        case "native error":
            with pytest.raises(GitCommandError):
                remote.read_enumerated_direct_ref(repository, name)
        case "symbolic":
            with pytest.raises(ValidationRejected, match="must be direct"):
                remote.read_enumerated_direct_ref(repository, name)
        case "missing":
            assert remote.read_enumerated_direct_ref(repository, name) is None
        case "revision":
            assert remote.read_enumerated_direct_ref(repository, name) == oid
    assert commands == (
        ["for-each-ref", "symbolic-ref"]
        if symbolic_code is not None
        else ["for-each-ref"]
    )


def test_fetched_candidate_keeps_its_existing_native_resolution_fallback():
    from unittest.mock import Mock

    from aitm_core.store import remote

    candidate = "refs/aitm/candidates/fixture"
    revision = "a" * 40
    repository = Mock()
    repository._oid.return_value = revision
    repository._run.side_effect = [
        CompletedProcess("for-each-ref", 0, b"", b""),
        CompletedProcess("symbolic-ref", 1, b"", b""),
        CompletedProcess("rev-parse", 0, revision.encode(), b""),
    ]
    assert remote._read_fetched_candidate(repository, candidate) == revision
    assert [call.args[0] for call in repository._run.call_args_list] == [
        "for-each-ref",
        "symbolic-ref",
        "rev-parse",
    ]
