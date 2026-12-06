"""Test the TIA snapshot parser against injected Git and filesystem responses."""

import subprocess
from pathlib import Path
from unittest.mock import Mock

import pytest

from tools.ci.tia import snapshot

OID = "a" * 40
SECOND = "b" * 40


@pytest.fixture
def reader(monkeypatch):
    monkeypatch.setattr(Path, "resolve", lambda self, *, strict: self)
    git = Mock(
        side_effect=[
            subprocess.CompletedProcess([], 0, b"git version 2.45\n", b""),
            subprocess.CompletedProcess([], 0, b"sha1\n/checkout\n", b""),
        ]
    )
    monkeypatch.setattr(snapshot.GitReader, "_run_git", staticmethod(git))
    reader = snapshot.GitReader(Path("/checkout"), "local", executable=Path("/git"))
    git.reset_mock(side_effect=True)
    return reader, git


def respond(git, payload, *, errors=b"", status=0):
    git.return_value = subprocess.CompletedProcess([], status, payload, errors)


def require_refusal(reason, operation, *args, **kwargs):
    with pytest.raises(snapshot.SnapshotUncertain) as error:
        operation(*args, **kwargs)
    assert error.value.reason == reason


def test_discovery_rejects_a_different_checkout(monkeypatch):
    monkeypatch.setattr(Path, "resolve", lambda self, *, strict: self)
    git = Mock(
        side_effect=[
            subprocess.CompletedProcess([], 0, b"git version 2.45\n", b""),
            subprocess.CompletedProcess([], 0, b"sha1\n/another-root\n", b""),
        ]
    )
    monkeypatch.setattr(snapshot.GitReader, "_run_git", staticmethod(git))

    require_refusal(
        "unsafe_path",
        snapshot.GitReader,
        Path("/checkout"),
        "local",
        executable=Path("/git"),
    )


def test_refuses_relative_explicit_git_and_continues_past_unsuitable_path_candidate(
    reader, monkeypatch
):
    reader, git = reader
    require_refusal("unsupported_profile", reader._resolve_git, Path("git"))
    git.assert_not_called()
    monkeypatch.setattr(
        snapshot.os, "get_exec_path", lambda: ["/one", "/two", "/three"]
    )
    monkeypatch.setattr(
        snapshot.shutil, "which", lambda command, *, path: f"{path}/{command}"
    )
    git.side_effect = [
        subprocess.CompletedProcess([], 0, b"not git\n", b""),
        subprocess.CompletedProcess([], 1, b"", b""),
        subprocess.CompletedProcess([], 0, b"git version 2.44\n", b""),
    ]

    assert reader._resolve_git(None) == b"git version 2.44\n"
    assert [args.args[1][0] for args in git.call_args_list] == [
        "/one/git",
        "/two/git",
        "/three/git",
    ]


def test_profile_discovery_preserves_the_reason_for_an_unreadable_runtime(reader):
    reader, git = reader
    git.side_effect = subprocess.TimeoutExpired(["git"], 1)
    require_refusal("command_timeout", reader._resolve_git, Path("/git"))


def test_unexpected_git_stderr_refuses_even_when_status_is_success(reader):
    reader, git = reader
    respond(git, b"partial output", errors=b"unexpected warning")
    require_refusal(
        "unreadable_input", reader.run, "command", failure="unreadable_input"
    )


def test_invalid_object_id_is_refused_without_invoking_git(reader):
    reader, git = reader
    for value in [None, "moving-branch", "A" * 40]:
        require_refusal("malformed_data", reader.oid, value)
    git.assert_not_called()


@pytest.mark.parametrize(
    ("response", "reason"),
    [
        (b"unexpected header\nbytes\n", "malformed_data"),
        (f"{OID} blob 7\nbytes\n".encode(), "malformed_data"),
        (f"{OID} commit 5\nbytes\n".encode(), "unsupported_object"),
        (f"{OID} blob 5\nbytes\n".encode(), "identity_mismatch"),
    ],
)
def test_object_parser_refuses_wrong_identity_kind_or_framing(reader, response, reason):
    reader, git = reader
    respond(git, response)

    require_refusal(reason, reader.object, OID, "blob")

    assert git.call_args.args[1][-2:] == ("cat-file", "--batch")
    assert git.call_args.args[-1] == OID.encode() + b"\n"


def test_commit_rejects_malformed_headers_after_pinned_object_read(reader, monkeypatch):
    reader, _ = reader
    load = Mock(return_value=b"author invalid\n\nmessage\n")
    monkeypatch.setattr(reader, "object", load)
    require_refusal("malformed_data", reader.commit, OID)
    load.assert_called_once_with(OID, "commit")


def tree_entry(mode, name, oid=OID):
    return mode + b" " + name + b"\0" + bytes.fromhex(oid)


@pytest.mark.parametrize(
    ("tree", "reason"),
    [
        (b"100644 a\0short", "malformed_data"),
        (tree_entry(b"100644", b"sub/file"), "malformed_data"),
        (tree_entry(b"100644", b"same") * 2, "malformed_data"),
        (tree_entry(b"100600", b"file"), "unsupported_object"),
    ],
)
def test_tree_rejects_truncation_duplicates_and_unsupported_modes(
    reader, monkeypatch, tree, reason
):
    reader, _ = reader
    load = Mock(return_value=tree)
    monkeypatch.setattr(reader, "object", load)
    require_refusal(reason, reader.tree_entries, OID)
    load.assert_called_once_with(OID, "tree")


def test_tree_enforces_entry_budget_before_returning_a_partial_tree(
    reader, monkeypatch
):
    reader, _ = reader
    monkeypatch.setattr(snapshot, "_ENTRY_LIMIT", 1)
    tree = tree_entry(b"100644", b"a") + tree_entry(b"100644", b"b")
    monkeypatch.setattr(reader, "object", Mock(return_value=tree))
    require_refusal("output_limit", reader.tree_entries, OID)


@pytest.mark.parametrize(
    "reply", [b"missing-trailing-newline", f"{OID} commit 2\n".encode()]
)
def test_batch_blob_verification_refuses_wrong_kind_or_framing(reader, reply):
    reader, git = reader
    entry = snapshot.Entry(b"file", "100644", OID)
    respond(git, reply)
    reason = "malformed_data" if b"newline" in reply else "unsupported_object"

    require_refusal(reason, reader.require_blobs, (entry,))

    assert git.call_args.args[1][-2:] == ("cat-file", "--batch-check")
    assert git.call_args.args[-1] == OID.encode() + b"\n"


def test_blob_only_calls_ignore_gitlinks_when_verifying_tree_but_refuse_direct_reads(
    reader,
):
    reader, git = reader
    link = snapshot.Entry(b"submodule", "160000", OID)
    assert reader.require_blobs((link,), ()) is None
    require_refusal("unsupported_object", reader.read_blob, link)
    git.assert_not_called()


@pytest.mark.parametrize(
    ("method", "payload", "args"),
    [
        ("nul_records", b"file\0\0", ()),
        ("head_ref", b"refs/heads/main", ()),
        ("head_oid", OID.encode(), ()),
        ("peel_commit", OID.encode(), ("refs/heads/main",)),
    ],
)
def test_ref_reader_refuses_missing_delimiters_and_empty_records(
    reader, method, payload, args
):
    reader, git = reader
    respond(git, payload)
    operation = getattr(reader, method)
    require_refusal(
        "malformed_data", operation, *(args if method != "nul_records" else (payload,))
    )


@pytest.mark.parametrize(
    ("response", "reason"),
    [
        (b"invalid-record\0", "malformed_data"),
        (f"100644 {OID} 4\tfile\0".encode(), "malformed_data"),
        (f"100644 {OID} 0\tfile\0".encode() * 2, "malformed_data"),
        (f"160000 {OID} 0\tsubmodule\0".encode(), "unsupported_object"),
    ],
)
def test_index_reader_refuses_malformed_or_unsupported_entries(
    reader, response, reason
):
    reader, git = reader
    respond(git, response)

    require_refusal(reason, reader.index_entries)

    assert git.call_args.args[1][-3:] == ("ls-files", "--stage", "-z")


@pytest.mark.parametrize(
    ("untracked", "ignored", "reason"),
    [
        (b"folder/\0", b"", "unsupported_object"),
        (b"file\0file\0", b"", "malformed_data"),
        (b"", b"file\0file\0", "malformed_data"),
        (b"folder\0", b"folder/\0", "malformed_data"),
    ],
)
def test_membership_rejects_duplicates_and_conflicting_classifications(
    reader, untracked, ignored, reason
):
    reader, git = reader
    git.side_effect = [
        subprocess.CompletedProcess([], 0, untracked, b""),
        subprocess.CompletedProcess([], 0, ignored, b""),
    ]
    require_refusal(reason, reader.membership)
    assert [args.args[1][-2:] for args in git.call_args_list][-1] == (
        "--ignored",
        "--directory",
    )


def test_merge_base_refuses_unterminated_output_and_removes_graft_environment(reader):
    reader, git = reader
    git.side_effect = [
        subprocess.CompletedProcess([], 0, b"false\n", b""),
        subprocess.CompletedProcess([], 0, OID.encode(), b""),
    ]

    require_refusal("malformed_data", reader.merge_base, OID, SECOND)

    assert git.call_args.args[1][-4:] == ("merge-base", "--all", OID, SECOND)
    assert "GIT_GRAFT_FILE" not in reader.env


@pytest.mark.parametrize(
    "invalid",
    [
        "bad-header",
        "missing-destination",
        "unknown-status",
        "existing-destination",
        "invalid-mode",
        "not-in-before",
    ],
)
def test_diff_parser_refuses_partial_and_inconsistent_changes(reader, invalid):
    reader, git = reader
    before = (snapshot.Entry(b"before", "100644", OID),)
    after = (snapshot.Entry(b"after", "100644", SECOND),)
    modes = "100644 100644"
    status, paths = "R100", b"before\0after\0"
    if invalid == "existing-destination":
        before += (snapshot.Entry(b"after", "100644", OID),)
    elif invalid == "missing-destination":
        paths = b"before\0"
    elif invalid == "unknown-status":
        status = "C100"
    elif invalid == "invalid-mode":
        modes, status, paths = "100644 100644", "A", b"after\0"
    elif invalid == "not-in-before":
        paths = b"unseen\0after\0"
    record = f":{modes} {OID} {SECOND} {status}".encode()
    if invalid == "bad-header":
        record = b"short"

    require_refusal(
        "malformed_data", reader.changes, record + b"\0" + paths, before, after
    )

    git.assert_not_called()
