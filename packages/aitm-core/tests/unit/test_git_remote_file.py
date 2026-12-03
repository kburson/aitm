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
