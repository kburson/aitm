"""Exercise cooperative hook guards through fake file, execution, and Git ports."""

from contextlib import nullcontext
from errno import ENOENT, ENOEXEC
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, call

import pytest

from aitm_core.models.common import LocalOutcome, StoreAnchor
from aitm_core.setup import hooks, init
from aitm_core.store.managed_files import ManagedEntry

ROOT = Path("/checkout")
DIRECTORY = ROOT / "hooks"
PLANNING = "refs/heads/planning"
TRUNK = "refs/heads/trunk"
OLD, NEW = "1" * 40, "2" * 40


def managed(data, *, inode=1):
    return ManagedEntry(data, 0o755, True, 1, inode, 1, ())


@pytest.fixture
def files_and_repo():
    files = Mock()
    files.configured_hooks_directory.return_value = DIRECTORY
    files.lock.return_value = nullcontext()
    repo = Mock(root=ROOT, oid_length=40)
    repo.hooks_directory.return_value = DIRECTORY
    return files, repo


@pytest.mark.parametrize(
    "mode",
    [
        "refresh",
        "same-backup",
        "backup-mismatch",
        "unreadable-hook",
        "unreadable-backup",
        "altered-wrapper",
    ],
)
def test_install_hooks_refreshes_owned_wrappers_and_refuses_unsafe_backups(
    monkeypatch, files_and_repo, mode
):
    files, repo = files_and_repo
    path = DIRECTORY / "pre-commit"
    original = path.with_name(".pre-commit.aitm-original")
    monkeypatch.setattr(hooks, "NAMES", ("pre-commit",))
    monkeypatch.setattr(
        hooks, "sys", SimpleNamespace(executable="/runtime/current-python")
    )
    fresh = hooks._wrapper("pre-commit")
    older = fresh.replace(b"current-python", b"old-python")
    current = managed(older if mode == "refresh" else b"original hook")
    stored = None
    if mode == "same-backup":
        stored = current
    elif mode == "backup-mismatch":
        stored = managed(b"previous hook", inode=9)
    elif mode == "altered-wrapper":
        current = managed(hooks.MARKER + b"changed")
    entries = {path: current, original: stored}

    def snapshot(selected):
        if (selected == path and mode == "unreadable-hook") or (
            selected == original and mode == "unreadable-backup"
        ):
            raise hooks.NotRegularFile("unsafe file")
        return entries[selected]

    def publish(selected, payload, mode, *, observed):
        assert (selected, payload, mode, observed) == (path, fresh, 0o755, current)
        entries[selected] = managed(payload)

    files.snapshot.side_effect = snapshot
    files.publish.side_effect = publish
    message = {
        "backup-mismatch": "backup already exists",
        "unreadable-hook": "non-regular hook",
        "unreadable-backup": "backup already exists",
        "altered-wrapper": "remove the changed AITM hook",
    }.get(mode)
    if message:
        with pytest.raises(ValueError, match=message):
            hooks.install_hooks(repo, files=files)
        files.publish.assert_not_called()
    else:
        report = hooks.install_hooks(repo, files=files)
        assert report.installed == ("pre-commit",)
        assert report.chained == (("pre-commit",) if mode == "same-backup" else ())
        files.publish.assert_called_once_with(path, fresh, 0o755, observed=current)
        files.backup.assert_not_called()


def test_inspection_skips_unreadable_backup_and_retains_owned_hook(
    monkeypatch, files_and_repo
):
    files, repo = files_and_repo
    monkeypatch.setattr(hooks, "NAMES", ("pre-commit",))
    files.snapshot.side_effect = [
        managed(hooks._wrapper("pre-commit")),
        hooks.NotRegularFile("bad backup"),
    ]
    report = hooks.inspect_hooks(repo, files=files)
    assert report.installed == ("pre-commit",)
    assert report.chained == ()


def test_hook_ownership_refuses_invalid_interpreter_encoding():
    name = "pre-push"
    suffix = f' -m aitm_core.setup.hooks {name} "$0" "$@"\n'.encode()
    assert not hooks._owned(managed(hooks.MARKER + b"exec \xff" + suffix), name)


def test_non_regular_ignore_file_is_not_replaced(files_and_repo):
    files, repo = files_and_repo
    files.snapshot.side_effect = hooks.NotRegularFile("unsafe ignore")
    with pytest.raises(ValueError, match="non-regular root .gitignore"):
        hooks.prepare_ignore(repo, files=files)
    files.publish.assert_not_called()


@pytest.mark.parametrize(
    "mode",
    ["invalid-head", "delete", "not-fast-forward", "invalid-history", "valid-history"],
)
def test_native_hook_guard_checks_planning_ref_continuity(
    monkeypatch, files_and_repo, mode
):
    _, repo = files_and_repo
    repo._run.return_value = SimpleNamespace(
        returncode=2 if mode == "invalid-head" else int(mode == "not-fast-forward"),
        stderr=b"failed reference",
        stdout=b"",
    )
    anchor = StoreAnchor(
        store_uuid="local",
        code_default_ref=TRUNK,
        planning_ref=PLANNING,
        planning_remote=None,
        root_commit=OLD,
    )
    installation = SimpleNamespace(
        repository=repo, store=anchor, validated_code_ref="refs/heads/verified"
    )
    validate = Mock(
        return_value=SimpleNamespace(
            outcome=LocalOutcome.REFUSED
            if mode == "invalid-history"
            else LocalOutcome.COMPLETED,
            reason="unverified history" if mode == "invalid-history" else None,
        )
    )
    monkeypatch.setattr(hooks, "validate_history", validate)
    new = "0" * 40 if mode == "delete" else NEW
    row = f"refs/heads/proposal {new} {PLANNING} {OLD}\n".encode()
    if mode == "invalid-head":
        with pytest.raises(hooks.GitCommandError, match="symbolic-ref"):
            hooks._guard(installation, "pre-commit", b"")
    elif mode == "valid-history":
        assert hooks._guard(installation, "pre-push", row) is None
    else:
        message = {
            "delete": "Deletion",
            "not-fast-forward": "fast-forward",
            "invalid-history": "Invalid planning ref update",
        }[mode]
        with pytest.raises(hooks.ValidationRejected, match=message):
            hooks._guard(installation, "pre-push", row)
    if mode.endswith("history"):
        adapted = anchor.model_copy(
            update={"code_default_ref": installation.validated_code_ref}
        )
        validate.assert_called_once_with(adapted, NEW, repository=repo)
    else:
        validate.assert_not_called()


@pytest.mark.parametrize(
    "mode", ["not-executable", "valid", "script-fallback", "other-error"]
)
def test_hook_runner_only_falls_back_to_shell_for_exec_format_errors(monkeypatch, mode):
    path = DIRECTORY / "original"
    access = Mock(return_value=mode != "not-executable")
    monkeypatch.setattr(hooks, "os", SimpleNamespace(access=access, X_OK=1))
    monkeypatch.setattr(Path, "is_file", Mock(return_value=True))
    launch = Mock(return_value=SimpleNamespace(returncode=4))
    if mode == "script-fallback":
        launch.side_effect = [
            OSError(ENOEXEC, "script format"),
            SimpleNamespace(returncode=4),
        ]
    elif mode == "other-error":
        launch.side_effect = OSError(ENOENT, "disappeared")
    monkeypatch.setattr(hooks, "subprocess", SimpleNamespace(run=launch))
    runner = hooks.NativeHookRunner()

    if mode == "other-error":
        with pytest.raises(OSError, match="disappeared"):
            runner.run(path, ["branch"], b"input")
    else:
        assert runner.run(path, ["branch"], b"input") == (
            0 if mode == "not-executable" else 4
        )
    if mode == "not-executable":
        launch.assert_not_called()
    else:
        expected = [call([str(path), "branch"], input=b"input", check=False)]
        if mode == "script-fallback":
            expected.append(
                call(["/bin/sh", str(path), "branch"], input=b"input", check=False)
            )
        assert launch.call_args_list == expected


class Console:
    def __init__(self, argv):
        self.argv = argv
        self.stdin = SimpleNamespace(buffer=BytesIO(b"input"))
        self.stderr = None


@pytest.mark.parametrize("mode", ["unsupported", "success", "guard-failure"])
def test_hook_cli_preserves_runner_exit_or_reports_guard_refusal(
    monkeypatch, capsys, mode
):
    hook = "other" if mode == "unsupported" else "pre-push"
    wrapper = DIRECTORY / hook
    monkeypatch.setattr(
        hooks, "sys", Console(["hooks", hook, str(wrapper), "original-arg"])
    )
    operation = Mock(return_value=7)
    if mode == "guard-failure":
        operation.side_effect = hooks.ValidationRejected("ref refused")
    monkeypatch.setattr(hooks, "_execute", operation)
    assert hooks.main() == (7 if mode == "success" else 1)
    if mode == "unsupported":
        operation.assert_not_called()
    else:
        operation.assert_called_once_with(hook, wrapper, ["original-arg"])
    if mode == "guard-failure":
        assert "AITM hook refused. ref refused" in capsys.readouterr().out


def test_execute_preserves_exact_git_stdin_and_chains_selected_original(
    monkeypatch, files_and_repo
):
    _, repo = files_and_repo
    wrapper = DIRECTORY / "pre-push"
    monkeypatch.setattr(hooks, "sys", Console([]))
    monkeypatch.setattr(hooks, "Repository", Mock(return_value=repo))
    monkeypatch.setattr(hooks, "state_directory", Mock(return_value=ROOT / "state"))
    monkeypatch.setattr(Path, "exists", Mock(return_value=True))
    installation = object()
    monkeypatch.setattr(
        init, "_active_installation", Mock(return_value=(installation, OLD))
    )
    guard = Mock()
    monkeypatch.setattr(hooks, "_guard", guard)
    runner = Mock()
    runner.run.return_value = 9
    assert hooks._execute("pre-push", wrapper, ["origin"], runner=runner) == 9
    guard.assert_called_once_with(installation, "pre-push", b"input")
    runner.run.assert_called_once_with(
        DIRECTORY / ".pre-push.aitm-original", ["origin"], b"input"
    )
