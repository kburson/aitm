"""Check local ref transaction framing and checkout parsing without Git."""

from pathlib import Path

import pytest

from aitm_core.store import refs
from aitm_core.store.objects import GitCommandError
from aitm_core.store.refs import GitRefAdapter, RefIdentity, RefUpdate, Worktree
from tests.unit.test_git_adapter_contract import git_process as git_process

BEFORE = "a" * 40
AFTER = "b" * 40
PLANNING = RefIdentity("refs/heads/records")
RECOVERY = RefIdentity("refs/aitm/recovery/preimage")


def test_worktree_listing_preserves_nul_framed_paths_and_literal_branch(git_process):
    repository, calls, respond = git_process
    respond(
        (
            0,
            b"worktree /fixture/two words\nnext\0branch refs/heads/records\0\0"
            b"worktree /fixture/detached\0detached\0\0",
            b"",
        )
    )
    assert GitRefAdapter(repository).worktrees() == (
        Worktree(Path("/fixture/two words\nnext"), PLANNING),
        Worktree(Path("/fixture/detached"), None),
    )
    assert [argv[3:] for argv, _ in calls] == [
        ("worktree", "list", "--porcelain", "-z")
    ]


def test_incomplete_worktree_listing_fails_closed(git_process):
    repository, _, respond = git_process
    respond((0, b"worktree /fixture/incomplete\0branch refs/heads/records\0", b""))
    with pytest.raises(GitCommandError, match="invalid worktree listing"):
        GitRefAdapter(repository).worktrees()


def test_ref_transaction_fences_every_update_and_creation(git_process):
    repository, calls, respond = git_process
    respond((0, b"", b""))
    GitRefAdapter(repository).apply_transaction(
        (RefUpdate(PLANNING, AFTER, BEFORE), RefUpdate(RECOVERY, BEFORE, None))
    )
    ((argv, options),) = calls
    assert argv[3:] == ("update-ref", "--stdin")
    assert (
        options["input"]
        == (
            f"start\noption no-deref\nupdate {PLANNING.name} {AFTER} {BEFORE}\n"
            f"option no-deref\ncreate {RECOVERY.name} {BEFORE}\nprepare\ncommit\n"
        ).encode()
    )


def test_continuity_batch_preserves_exact_verify_delete_and_absence(git_process):
    repository, calls, respond = git_process
    selected = GitRefAdapter(repository)
    state = getattr(refs, "ContinuityRefState", None)
    assert callable(state)
    route = "c" * 64
    prefix = f"refs/aitm/planning/{route}"
    before = state(checkpoint=BEFORE, valid=AFTER, writer=None, marker=None)
    after = state(checkpoint=BEFORE, valid=None, writer=None, marker=AFTER)
    respond((128, b"", b"prepared ref disagrees"))
    with pytest.raises(GitCommandError, match="prepared ref disagrees"):
        selected.publish_continuity(route, before, after)

    ((argv, options),) = calls
    assert argv[3:] == ("update-ref", "--stdin")
    assert (
        options["input"]
        == (
            f"start\noption no-deref\nverify {prefix}/checkpoint {BEFORE}\n"
            f"option no-deref\ndelete {prefix}/valid {AFTER}\n"
            f"option no-deref\nverify {PLANNING.name} {'0' * 40}\n"
            f"option no-deref\nupdate {prefix}/journal {AFTER} {'0' * 40}\n"
            "prepare\ncommit\n"
        ).encode()
    )


def test_refresh_pin_keeps_direct_compare_and_swap_failure(git_process):
    repository, calls, respond = git_process
    selected = GitRefAdapter(repository)
    update = getattr(selected, "compare_and_swap_refresh_pin", None)
    assert callable(update)
    route = "c" * 64
    pin = f"refs/aitm/policy/{route}/validated"
    respond((0, b"", b""), (128, b"", b"pin expected object disagrees"))
    update(pin, BEFORE, None)
    with pytest.raises(GitCommandError, match="pin expected object disagrees"):
        update(pin, AFTER, BEFORE)

    assert [argv[3:] for argv, _ in calls] == [
        ("update-ref", "--no-deref", pin, BEFORE, "0" * 40),
        ("update-ref", "--no-deref", pin, AFTER, BEFORE),
    ]


def test_refresh_pin_does_not_authorize_planning_or_other_refs(git_process):
    repository, calls, _ = git_process
    selected = GitRefAdapter(repository)
    update = getattr(selected, "compare_and_swap_refresh_pin", None)
    assert callable(update)
    with pytest.raises(ValueError, match="private refresh pin"):
        update(PLANNING.name, AFTER, BEFORE)
    assert calls == []


@pytest.mark.parametrize(
    "ref",
    ("refs/heads/records\ncommit", "refs/heads/records^", "refs/heads/records@{1}"),
    ids=("control-character", "parent-selector", "reflog-selector"),
)
def test_malformed_ref_identity_refuses_nonliteral_values(ref):
    with pytest.raises(ValueError, match="literal ref"):
        RefIdentity(ref)


@pytest.mark.parametrize(
    ("update", "message"),
    [
        (RefUpdate(PLANNING, "0" * 40, BEFORE), "nonzero revision"),
        (RefUpdate(PLANNING, AFTER, "0" * 40), "None to require an absent ref"),
    ],
)
def test_ref_updates_do_not_accept_git_zero_oid_sentinels(git_process, update, message):
    repository, calls, _ = git_process
    with pytest.raises(ValueError, match=message):
        GitRefAdapter(repository).apply_transaction((update,))
    assert calls == []
