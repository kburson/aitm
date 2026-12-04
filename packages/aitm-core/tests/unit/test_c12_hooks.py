"""Cover literal pre-push routing and stable ignore proposals in isolation."""

import pytest

from aitm_core.setup.hooks import ignore_proposal, push_updates

TARGET = "refs/heads/team/records"


@pytest.mark.parametrize(
    ("original", "expected"),
    [
        (b"", b"/.aitm/\n"),
        (b"keep", b"keep\n/.aitm/\n"),
        (b"keep\n", b"keep\n/.aitm/\n"),
        (b"keep\r\n", b"keep\r\n/.aitm/\r\n"),
        (b".aitm/\n", b".aitm/\n/.aitm/\n"),
        (b"keep\n/.aitm/\n", b"keep\n/.aitm/\n"),
        (b"# /.aitm/\n", b"# /.aitm/\n/.aitm/\n"),
    ],
)
def test_ignore_proposal(original, expected):
    assert ignore_proposal(original) == expected
    assert ignore_proposal(expected) == expected


@pytest.mark.parametrize("length", [40, 64])
def test_updates_use_actual_object_format(length):
    first, second = "a" * length, "b" * length
    records = (
        f"local {first} {TARGET} {second}\nlocal {second} {TARGET}-review {first}\n"
    )
    assert push_updates(records.encode(), TARGET, length) == ((first, second),)


@pytest.mark.parametrize(
    "row",
    [
        b"one two three",
        b"one two three four five",
        f"local invalid {TARGET} {'0' * 40}".encode(),
        f"local {'0' * 40} {TARGET} {'B' * 40}".encode(),
        f"local {'a' * 39} {TARGET} {'0' * 40}".encode(),
    ],
)
def test_malformed_planning_updates_fail_closed(row):
    with pytest.raises(ValueError, match="pre-push"):
        push_updates(row, TARGET, 40)


def test_hook_install_policy_keeps_original_and_reuses_exact_wrapper():
    from contextlib import contextmanager
    from dataclasses import replace
    from pathlib import Path
    from types import SimpleNamespace

    from aitm_core.setup import hooks
    from aitm_core.store.managed_files import ManagedEntry

    directory = Path("/fixture/configured-hooks")
    target = directory / "pre-push"
    backup = hooks._backup(target)
    foreign = ManagedEntry(b"foreign hook\n", 0o700, True, 3, 7, 1, ())
    entries = {target: foreign}
    changes = []

    @contextmanager
    def lock(path):
        assert path == directory / ".aitm-install.lock"
        changes.append("lock")
        yield

    def publish(path, data, mode, *, observed):
        assert entries.get(path) == observed
        assert mode == 0o755
        entries[path] = ManagedEntry(data, mode, True, 3, len(entries) + 100, 1, ())
        changes.append(path)

    def link(path, saved, *, observed):
        assert (path, saved, observed) == (target, backup, foreign)
        entries[path] = entries[saved] = replace(foreign, links=2)
        changes.append(saved)
        return entries[path]

    repo = SimpleNamespace(hooks_directory=lambda: directory)
    files = SimpleNamespace(
        configured_hooks_directory=lambda path: path,
        lock=lock,
        snapshot=entries.get,
        publish=publish,
        backup=link,
    )
    result = hooks.install_hooks(repo, files=files)
    assert result == hooks.HookReport(directory, hooks.NAMES, ("pre-push",))
    assert entries[backup].content == foreign.content and entries[backup].mode == 0o700
    assert changes == [
        "lock",
        directory / "pre-commit",
        directory / "pre-merge-commit",
        backup,
        target,
    ]
    changes.clear()
    assert hooks.install_hooks(repo, files=files) == result
    assert changes == ["lock"]

    entries[target] = replace(entries[target], content=hooks.MARKER + b"modified")
    with pytest.raises(ValueError, match="changed AITM hook"):
        hooks.install_hooks(repo, files=files)
    assert entries[backup].content == foreign.content


def test_ignore_policy_uses_observed_mode_and_keeps_exact_line_endings():
    from pathlib import Path
    from types import SimpleNamespace
    from unittest.mock import Mock

    from aitm_core.setup.hooks import prepare_ignore
    from aitm_core.store.managed_files import ManagedEntry

    repo = SimpleNamespace(root=Path("/fixture/worktree"))
    existing = ManagedEntry(b"preserve\r\n", 0o640, False, 3, 1, 1, ())
    files = SimpleNamespace(snapshot=Mock(return_value=existing), publish=Mock())
    assert prepare_ignore(repo, files=files)
    files.publish.assert_called_once_with(
        repo.root / ".gitignore", b"preserve\r\n/.aitm/\r\n", 0o640, observed=existing
    )


def test_ignore_landing_compares_worktree_bytes_to_exact_selected_head():
    from pathlib import Path
    from types import SimpleNamespace
    from unittest.mock import Mock

    from aitm_core.setup import hooks
    from aitm_core.store.objects import GitCommandError

    root = Path("/fixture/worktree")
    head = "a" * 40
    tree = "b" * 40
    content = b"/.aitm/\n"
    repo = SimpleNamespace(
        root=root,
        read_head=Mock(return_value=head),
        read_tree=Mock(return_value=SimpleNamespace(tree=tree)),
        read_blobs=Mock(return_value={".gitignore": content}),
    )
    files = SimpleNamespace(
        snapshot=Mock(return_value=SimpleNamespace(content=content))
    )
    assert hooks.ignore_landing_commands(repo, files=files) == ()
    repo.read_tree.assert_called_once_with(head)
    repo.read_blobs.assert_called_once_with(tree, (".gitignore",))
    files.snapshot.assert_called_once_with(root / ".gitignore")

    files.snapshot.return_value = SimpleNamespace(content=b"different\n")
    assert hooks.ignore_landing_commands(repo, files=files) == hooks.IGNORE_COMMANDS
    files.snapshot.return_value = None
    with pytest.raises(FileNotFoundError, match=r"\.gitignore"):
        hooks.ignore_landing_commands(repo, files=files)

    repo.read_tree.reset_mock()
    failure = GitCommandError("rev-parse", b"unborn HEAD")
    repo.read_head.side_effect = failure
    with pytest.raises(GitCommandError) as rejected:
        hooks.ignore_landing_commands(repo, files=files)
    assert rejected.value is failure
    repo.read_tree.assert_not_called()


@pytest.mark.parametrize(
    ("hook", "arguments", "supplied", "status"),
    [
        ("pre-push", ["origin", "fixture"], b"exact\x00\n", 17),
        ("pre-commit", [], None, 0),
    ],
)
def test_selected_hook_runner_receives_exact_foreign_command(
    monkeypatch, hook, arguments, supplied, status
):
    from io import BytesIO
    from pathlib import Path
    from types import SimpleNamespace
    from unittest.mock import MagicMock, Mock

    from aitm_core.setup import hooks

    state = Mock(spec=["exists", "is_symlink"])
    state.exists.return_value = False
    state.is_symlink.return_value = False
    monkeypatch.setattr(hooks, "Repository", lambda *_: object())
    directory = MagicMock()
    directory.__truediv__.return_value = state
    monkeypatch.setattr(hooks, "state_directory", lambda _: directory)
    monkeypatch.setattr(
        hooks,
        "sys",
        SimpleNamespace(stdin=SimpleNamespace(buffer=BytesIO(b"exact\x00\n"))),
    )
    runner = Mock()
    runner.run.return_value = status
    wrapper = Path("/fixture/custom hooks") / hook

    assert hooks._execute(hook, wrapper, arguments, runner=runner) == status
    runner.run.assert_called_once_with(hooks._backup(wrapper), arguments, supplied)
