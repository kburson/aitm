from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from test_monitor_scope import SOURCE, NativeScopeFixture

from aitm_usage._monitor_qualification import (
    _LiveSourceTuple,
    _LiveSourceUnavailable,
)
from aitm_usage.ledger import LedgerError, _pin_directory
from aitm_usage.monitor_journal import RoutingJournal
from aitm_usage.monitor_registry import Registry
from aitm_usage.monitor_scope import ScopeState


@pytest.fixture
def installed(tmp_path, monkeypatch):
    from aitm_usage import _isolated_qualification as pilot
    from aitm_usage.client_runtime import OWNER_PROOF

    monkeypatch.setattr(
        "aitm_usage.ledger._control_root", lambda: tmp_path / "writer-guards"
    )
    with monkeypatch.context() as setup:
        setup.setattr(Registry, "_require_live_source", lambda *_, **__: object())
        native = NativeScopeFixture(tmp_path, monkeypatch)
    native.transcripts.chmod(0o700)
    for name in ("control", "provider", "workspace", "image"):
        (tmp_path / name).mkdir(mode=0o700)
    native.append()
    binary = tmp_path / "candidate"
    binary.write_bytes(b"exact installed image")
    expected = _LiveSourceTuple(
        "codex", "codex-desktop-macos", "Darwin", "arm64", "0.167.0-alpha.3.2", 1
    )
    key = tmp_path / "control" / "owner"
    OWNER_PROOF.create_key(key)
    layout = pilot._PilotLayout.create(
        tmp_path / "control",
        tmp_path / "provider",
        tmp_path / "workspace",
        tmp_path / "image",
        native.transcripts,
    )

    def sign(payload):
        return OWNER_PROOF.sign(key, payload)

    from hashlib import sha256

    digest = sha256(binary.read_bytes()).hexdigest()
    original_resolver = pilot._approved_pilot_tuple
    original_collector = pilot._collect_host_installation
    with monkeypatch.context() as host:
        host.setattr(pilot, "_collect_host_installation", lambda *_: "a" * 64)
        host.setattr(
            pilot,
            "_approved_pilot_tuple",
            lambda candidate: expected if candidate == digest else None,
        )
        with (
            native.registry.writer() as writer,
            pilot._OpenedExecutable.copy(
                binary, tmp_path / "image" / "candidate"
            ) as image,
        ):
            owner = key.with_suffix(".pub").read_bytes()
            issuer = pilot._prepare_isolated_issuer(writer, layout, image, None, owner)
            now = datetime.now(UTC)

            def activate():
                payload = issuer.proposal("activate", 1, now + timedelta(minutes=5))
                return pilot._install_isolated_profile(issuer, payload, sign(payload))

            def revoke():
                payload = issuer.proposal("revoke", 2, now + timedelta(minutes=5))
                issuer.revoke(payload, sign(payload))

            yield native, writer, issuer, activate, revoke, sign

    assert pilot._approved_pilot_tuple is original_resolver
    assert pilot._collect_host_installation is original_collector
    with native.registry.writer() as reopened:
        assert reopened._live_profile is None
        with pytest.raises(_LiveSourceUnavailable) as caught:
            ScopeState(reopened).read_source(SOURCE, native.locator())
        assert type(caught.value) is _LiveSourceUnavailable


@pytest.fixture
def installed_policy(monkeypatch):
    import stat
    from hashlib import sha256
    from io import BytesIO
    from types import SimpleNamespace

    from test_monitor_journal import _ClaimJournalRows, _Rows
    from test_monitor_scope import MemoryNativeScopeFixture

    from aitm_usage import _isolated_qualification as pilot
    from aitm_usage import monitor_journal, monitor_registry

    native = MemoryNativeScopeFixture(monkeypatch)
    native.append()
    paths = tuple(
        native.transcripts.with_name(name)
        for name in ("owner", "provider", "workspace", "image")
    )
    roots = {
        str(path): monitor_registry._PhysicalDirectory(
            str(path), native.files._identity(path)
        )
        for path in paths
    }
    directory = monitor_registry._directory

    def observed_directory(path, *, private):
        assert private
        return roots[path] if path in roots else directory(path, private=True)

    monkeypatch.setattr(pilot, "_directory", observed_directory)
    layout = pilot._PilotLayout.create(*paths, native.transcripts)
    files = native.state_files
    session = layout.native_session("fixture-session")
    files.files[session] = {"updates.jsonl": b'{"fixture":true}\n', "usage.json": b"{}"}
    closure = pilot._NativeClosure(
        session.name,
        "fixture-prompt",
        "fixture-event",
        datetime.now(UTC),
        *(
            sha256(files.files[session][name]).hexdigest()
            for name in ("updates.jsonl", "usage.json")
        ),
        sha256(b"fixture closure receipt").hexdigest(),
    )

    class ImageBytes(BytesIO):
        def fileno(self):
            return 117

    data = b"exact installed image"
    image_info = SimpleNamespace(
        st_mode=stat.S_IFREG | 0o500,
        st_uid=501,
        st_nlink=1,
        st_dev=2,
        st_ino=117,
    )

    def file_info(fd):
        assert fd == image.stream.fileno()
        return image_info

    def check_acl(fd, *, ancestor):
        assert fd == image.stream.fileno() and not ancestor

    def path_info(path):
        assert path == image.path
        return image_info

    filesystem = SimpleNamespace(
        descriptor_info=file_info,
        path_info=path_info,
        effective_uid=lambda: 501,
        check_acl=check_acl,
    )
    image = pilot._OpenedExecutable(
        paths[-1] / "candidate",
        ImageBytes(data),
        (2, 117),
        sha256(data).hexdigest(),
        filesystem,
    )

    def publish(pinned, name, raw, *, replace_pending, before_commit):
        assert (
            pinned.path == files.root
            and name == pilot._REVISION_FILE
            and replace_pending
        )
        before_commit()
        files.files[pinned.path][name] = raw
        return True

    def sign(payload):
        return sha256(b"fixture external signature\0" + payload).digest()

    def verify_owner(control, owner, payload, signature):
        assert control == layout.control and owner.startswith(
            b"aitm-qualification-owner "
        )
        return sign(payload) == signature

    monkeypatch.setattr(pilot, "_pin_directory", files.pin)
    monkeypatch.setattr(pilot, "_read_private", files.read)
    monkeypatch.setattr(pilot, "_publish", publish)
    monkeypatch.setattr(pilot, "OWNER_PROOF", SimpleNamespace(verify=verify_owner))

    class JournalRows(_ClaimJournalRows):
        def execute(self, sql, parameters=()):
            if sql == "SELECT COALESCE(MAX(sequence), 0) FROM commits":
                return super().execute(
                    "SELECT coalesce(max(sequence), 0) FROM commits", parameters
                )
            if sql == "SELECT count(*) FROM claims":
                assert not parameters
                return _Rows([(len(self.claims),)])
            return super().execute(sql, parameters)

    rows = JournalRows(native.evidence)

    def open_journal(writer):
        assert (
            writer.root == native.registry.root
            and writer.source_evidence() == rows.evidence
        )
        return rows

    monkeypatch.setattr(monitor_journal, "JournalStore", open_journal)
    with native.registry.writer() as writer:
        (source,) = writer.view().sources
        expected = _LiveSourceTuple.from_approval(source)
        writer._live_profile = None
        monkeypatch.setattr(
            pilot,
            "_approved_pilot_tuple",
            lambda digest: expected if digest == image.sha256 else None,
        )
        issuer = pilot._prepare_isolated_issuer(
            writer, layout, image, closure, b"ssh-ed25519 " + b"a" * 68
        )

        def activate():
            payload = issuer.proposal(
                "activate", 1, datetime.now(UTC) + timedelta(minutes=5)
            )
            return pilot._install_isolated_profile(issuer, payload, sign(payload))

        def revoke():
            payload = issuer.proposal(
                "revoke", 2, datetime.now(UTC) + timedelta(minutes=5)
            )
            issuer.revoke(payload, sign(payload))

        yield native, writer, issuer, activate, revoke, sign


def _durable(journal, native):
    view = journal.as_of()
    with journal._store.transaction() as conn:
        (tip,) = conn.execute(
            "SELECT COALESCE(MAX(sequence), 0) FROM commits"
        ).fetchone()
        assert view.sequence == tip
        assert conn.execute("SELECT count(*) FROM claims").fetchone() == (
            len(view.claims),
        )
    return (
        view,
        journal.cursor_for(SOURCE, native.locator()),
        journal.coverage_changes(0),
    )


@pytest.mark.parametrize("admitted", (True, False))
@pytest.mark.parametrize("retry", (True, False))
def test_admission_drives_private_denial_without_a_journal_change(
    installed_policy, monkeypatch, admitted, retry
):
    native, writer, _, activate, revoke, _ = installed_policy
    activate()
    scopes = ScopeState(writer)
    journal = RoutingJournal(writer, scopes)
    locator = native.locator()
    healthy = journal.prepare(SOURCE, locator)
    assert healthy.candidates and healthy._read.batch._admitted
    if admitted:
        prepared = healthy
    else:
        find_readers = scopes._admitted_readers

        def verify_then_remove(*args):
            assert find_readers(*args)
            return frozenset()

        with monkeypatch.context() as patch:
            patch.setattr(scopes, "_admitted_readers", verify_then_remove)
            prepared = journal.prepare(SOURCE, locator)
        assert not prepared.candidates and not prepared._read.batch._admitted
    assert prepared.progress == healthy.progress
    if retry:
        journal.reserve_batch(healthy)
        assert journal.cursor_for(SOURCE, locator) == prepared.progress
    else:
        assert journal.cursor_for(SOURCE, locator) is None

    before = _durable(journal, native)
    original_view = writer.view()
    (source,) = original_view.sources
    original_profile = writer._live_profile
    expected_installation = writer.source_evidence().pseudonymize(
        "excluded-installation", f"{SOURCE}:{source.directory.identity}"
    )
    revoke()
    assert writer.view() == original_view
    routes = [lambda: journal.reserve_batch(prepared)]
    if admitted:
        candidate = prepared.candidates[0]
        routes.append(lambda: journal.reserve(candidate, prepared.progress))
    for reserve in routes:
        with pytest.raises(_LiveSourceUnavailable) as captured:
            reserve()
        assert type(captured.value) is _LiveSourceUnavailable
        if admitted:
            decision = captured.value.decision
            assert decision is not None and decision.source_id == SOURCE
            assert decision.installation == expected_installation
            assert decision.generation == original_profile.generation
        else:
            assert captured.value.decision is None
        assert _durable(journal, native) == before
        assert _durable(RoutingJournal(writer, ScopeState(writer)), native) == before


@pytest.mark.parametrize("fault", (TypeError, KeyError))
def test_reader_exceptions_fail_closed_and_fresh_writer_starts_closed(
    installed_policy, monkeypatch, fault
):
    from aitm_usage import _isolated_qualification as pilot

    native, writer, _, activate, _, _ = installed_policy
    assert writer._live_profile is None
    activate()
    journal = RoutingJournal(writer, ScopeState(writer))
    prepared = journal.prepare(SOURCE, native.locator())
    assert prepared.candidates
    before = _durable(journal, native)

    def unreadable(*_):
        raise fault("protected reader failure")

    monkeypatch.setattr(pilot, "_read_private", unreadable)
    with pytest.raises(_LiveSourceUnavailable) as captured:
        journal.reserve_batch(prepared)
    assert captured.value.decision is not None
    assert _durable(journal, native) == before
    assert Registry(writer.root)._live_profile is None


def test_valid_owner_signature_is_bound_to_revision_and_lease(installed):
    from concurrent.futures import ThreadPoolExecutor

    from aitm_usage import _isolated_qualification as pilot

    native, writer, issuer, activate, _, sign = installed
    expires = datetime.now(UTC) + timedelta(minutes=5)
    proposal = issuer.proposal("activate", 1, expires)
    bogus = issuer.proposal("activate", 1, expires + timedelta(seconds=1))
    with pytest.raises(LedgerError):
        pilot._install_isolated_profile(issuer, bogus, sign(proposal))
    assert writer._live_profile is None
    proof = activate()
    with ThreadPoolExecutor(max_workers=1) as task:
        assert task.submit(writer._live_profile.current, proof).result() is False
    with pytest.raises(LedgerError):
        pilot._install_isolated_profile(issuer, proposal, sign(proposal))
    assert RoutingJournal(writer, ScopeState(writer)).prepare(SOURCE, native.locator())
    saved_view = writer.view()
    with _pin_directory(writer.root) as root:
        Path(root.path, "isolated-qualification.json").write_bytes(b"{}")
    journal = RoutingJournal(writer, ScopeState(writer))
    with pytest.raises(_LiveSourceUnavailable):
        journal.prepare(SOURCE, native.locator())
    assert writer.view() == saved_view
    assert journal.coverage_changes(0) == ()


def _assert_native_copy_preserves_executable_custody(image, monkeypatch):
    import stat

    from aitm_usage import _isolated_qualification as pilot

    source = image.path.parent.parent / "candidate"
    original = image.path.stat()
    assert stat.S_IMODE(original.st_mode) == 0o500
    assert image.path.read_bytes() == source.read_bytes()
    with pytest.raises(FileExistsError):
        with pilot._OpenedExecutable.copy(source, image.path):
            pytest.fail("Copy replaced an existing executable")
    assert image.path.stat().st_ino == original.st_ino
    image.check()

    target = image.path.with_name("swapped")
    displaced = image.path.with_name("displaced")
    open_at = image.filesystem.open_read_at

    def swap_before_reopen(parent, name):
        if name == target.name:
            target.rename(displaced)
            target.write_bytes(source.read_bytes())
            target.chmod(0o500)
        return open_at(parent, name)

    with monkeypatch.context() as race:
        race.setattr(image.filesystem, "open_read_at", swap_before_reopen)
        with pytest.raises(
            LedgerError, match="Isolated source qualification is unavailable"
        ):
            with pilot._OpenedExecutable.copy(source, target):
                pytest.fail("Copy accepted a different inode with identical bytes")

    search_only = source.parent / "search-only"
    search_only.mkdir()
    known_binary = search_only / "candidate"
    data = source.read_bytes()
    known_binary.write_bytes(data)
    search_only.chmod(0o100)
    try:
        with pilot._OpenedExecutable.copy(
            known_binary, image.path.with_name("from-search-only")
        ) as copied:
            assert copied.path.read_bytes() == data
            copied.check()
    finally:
        search_only.chmod(0o700)


@pytest.mark.parametrize("phase", ("prepare", "staged"))
def test_late_recheck_refusal_is_private_and_rolls_back(request, monkeypatch, phase):
    installed = request.getfixturevalue(
        "installed" if phase == "staged" else "installed_policy"
    )
    native, writer, issuer, activate, revoke, _ = installed
    if after_staging := phase == "staged":
        _assert_native_copy_preserves_executable_custody(issuer._image, monkeypatch)
    activate()
    journal = RoutingJournal(writer, ScopeState(writer))
    locator = native.locator()
    before = _durable(journal, native)
    if not after_staging:
        verify = journal._fresh_view

        def lose_currentness(*args, **kwargs):
            revoke()
            return verify(*args, **kwargs)

        monkeypatch.setattr(journal, "_fresh_view", lose_currentness)

        def operation():
            return journal.prepare(SOURCE, locator)

    else:
        prepared = journal.prepare(SOURCE, locator)
        write = journal._write_progress

        def lose_currentness(*args):
            write(*args)
            revoke()

        monkeypatch.setattr(journal, "_write_progress", lose_currentness)

        def operation():
            return journal.reserve_batch(prepared)

    with pytest.raises(_LiveSourceUnavailable) as caught:
        operation()
    assert type(caught.value) is _LiveSourceUnavailable
    assert caught.value.decision is not None
    assert _durable(journal, native) == before
    assert _durable(RoutingJournal(writer, ScopeState(writer)), native) == before


@pytest.fixture
def source_pilot():
    import runpy

    repo = Path(__file__).resolve().parents[3]
    return runpy.run_path(str(repo / "tools/qualification/isolated_grok_pilot.py"))


def test_pilot_generated_public_proof_uses_selected_filesystem(
    source_pilot, tmp_path, monkeypatch
):
    from types import SimpleNamespace
    from unittest.mock import Mock, call

    class StopAfterPublicProof(Exception):
        pass

    prove = source_pilot["_prove"]
    key = tmp_path / "owner"
    key.with_suffix(".pub").write_bytes(b"direct read sentinel")
    writer, image, closure = object(), object(), object()
    layout = SimpleNamespace(control=tmp_path)
    sequence = Mock()
    public_bytes = b"inert selected public material"
    sequence.filesystem.read_owner_public.return_value = public_bytes
    sequence.prepare.side_effect = StopAfterPublicProof
    monkeypatch.setitem(prove.__globals__, "OWNER_PROOF", sequence.owner)
    monkeypatch.setitem(prove.__globals__, "_PROOF_FILESYSTEM", sequence.filesystem)
    monkeypatch.setitem(prove.__globals__, "_prepare_isolated_issuer", sequence.prepare)

    with pytest.raises(StopAfterPublicProof):
        prove(writer, layout, image, closure)

    assert sequence.mock_calls == [
        call.owner.create_key(key),
        call.filesystem.read_owner_public(key),
        call.prepare(writer, layout, image, closure, public_bytes),
    ]


def test_pilot_scratch_creation_uses_selected_filesystem_in_parent_order(
    source_pilot, tmp_path, monkeypatch
):
    import platform
    from contextlib import nullcontext
    from types import SimpleNamespace
    from unittest.mock import Mock, call

    class ScratchReady(Exception):
        pass

    capture = source_pilot["_capture"]
    planned = source_pilot["_pilot"]
    namespace = capture.__globals__
    filesystem = Mock()
    monkeypatch.setitem(namespace, "_filesystem", filesystem)
    hook_publication = Mock(side_effect=ScratchReady)
    monkeypatch.setitem(namespace, "_put_private", hook_publication)
    launcher = Mock()
    paths = SimpleNamespace(control=tmp_path / "control")
    image = SimpleNamespace(path=tmp_path / "inert-image")
    with pytest.raises(ScratchReady):
        capture(
            paths, image, "fixture", tmp_path / "provider", tmp_path, launcher=launcher
        )
    assert filesystem.mock_calls == [
        call.make_directory(tmp_path / ".grok"),
        call.make_directory(tmp_path / ".grok" / "hooks"),
    ]
    assert hook_publication.call_args.args[:2] == (
        tmp_path / ".grok" / "hooks",
        "prompt.json",
    )
    assert not launcher.mock_calls

    filesystem.reset_mock()
    scratch = tmp_path / "pilot"
    temporary = Mock(return_value=nullcontext(scratch))
    layout = Mock()
    layout.create.side_effect = ScratchReady
    login = Mock(side_effect=AssertionError("unexpected owner login access"))
    monkeypatch.setitem(namespace, "TemporaryDirectory", temporary)
    monkeypatch.setitem(namespace, "_PilotLayout", layout)
    monkeypatch.setitem(namespace, "_read_login", login)
    monkeypatch.setattr(platform, "system", lambda: "Darwin")
    monkeypatch.setattr(platform, "machine", lambda: "arm64")
    with pytest.raises(ScratchReady):
        planned(image.path, tmp_path / "unused-login")
    temporary.assert_called_once_with(prefix="aitm-grok-pilot-", dir="/private/tmp")
    assert filesystem.mock_calls == [
        call.make_directory(scratch / "c"),
        call.make_directory(scratch / "p"),
        call.make_directory(scratch / "w"),
        call.make_directory(scratch / "executable"),
        call.make_directory(scratch / "p" / "sessions"),
    ]
    layout.create.assert_called_once_with(
        scratch / "c",
        scratch / "p",
        scratch / "w",
        scratch / "executable",
        scratch / "p" / "sessions",
    )
    login.assert_not_called()


def test_pilot_source_binding_uses_selected_clean_checkout_and_issuer(
    source_pilot, tmp_path, monkeypatch
):
    import sys
    from hashlib import sha256
    from unittest.mock import Mock, call

    binding = source_pilot["_source_binding"]
    runner = tmp_path / "tools/qualification/inert_runner.py"
    issuer = tmp_path / "packages/aitm-usage/src/aitm_usage/inert_issuer.py"
    monkeypatch.setitem(binding.__globals__, "__file__", str(runner))
    module = sys.modules[binding.__globals__["_install_isolated_profile"].__module__]
    monkeypatch.setattr(module, "__file__", str(issuer))
    git = Mock()
    git.tracked_status.return_value = b""
    git.head_tree.return_value = ("a" * 40, "b" * 40)
    filesystem = Mock()
    filesystem.resolve.side_effect = Path
    filesystem.source_bytes.side_effect = {
        runner: b"runner",
        issuer: b"issuer",
    }.__getitem__

    assert binding(git=git, filesystem=filesystem) == {
        "commit": "a" * 40,
        "tree": "b" * 40,
        "runner_sha256": sha256(b"runner").hexdigest(),
        "issuer_sha256": sha256(b"issuer").hexdigest(),
    }
    assert git.mock_calls == [call.tracked_status(tmp_path), call.head_tree(tmp_path)]
    assert filesystem.source_bytes.call_args_list == [call(runner), call(issuer)]

    git.reset_mock()
    filesystem.source_bytes.reset_mock()
    git.tracked_status.return_value = b" M tracked.py\n"
    with pytest.raises(LedgerError, match="exact source binding"):
        binding(git=git, filesystem=filesystem)
    git.head_tree.assert_not_called()
    filesystem.source_bytes.assert_not_called()

    git.tracked_status.return_value = b""
    monkeypatch.setattr(module, "__file__", str(tmp_path / "foreign_issuer.py"))
    with pytest.raises(LedgerError, match="exact source binding"):
        binding(git=git, filesystem=filesystem)
    git.head_tree.assert_not_called()
    filesystem.source_bytes.assert_not_called()


def test_pilot_source_git_preserves_selected_command_and_timeout(
    source_pilot, tmp_path, monkeypatch
):
    from types import SimpleNamespace
    from unittest.mock import Mock, call

    run = Mock(
        side_effect=[
            SimpleNamespace(stdout=b" M tracked.py\n"),
            SimpleNamespace(stdout=f"{'a' * 40}\n{'b' * 40}\n"),
        ]
    )
    monkeypatch.setattr(source_pilot["subprocess"], "run", run)
    git = source_pilot["PilotSourceGit"]()

    assert git.tracked_status(tmp_path) == b" M tracked.py\n"
    assert git.head_tree(tmp_path) == ("a" * 40, "b" * 40)
    command = ["/usr/bin/git", "-C", str(tmp_path)]
    assert run.call_args_list == [
        call(
            [*command, "status", "--porcelain", "--untracked-files=no"],
            capture_output=True,
            check=True,
            timeout=10,
        ),
        call(
            [*command, "rev-parse", "HEAD", "HEAD^{tree}"],
            capture_output=True,
            check=True,
            timeout=10,
            text=True,
        ),
    ]


def test_pilot_source_adapters_read_offline_checkout(
    source_pilot, tmp_path, monkeypatch
):
    import os
    import subprocess

    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR"):
        monkeypatch.delenv(key, raising=False)
    repo = tmp_path / "checkout"
    repo.mkdir()

    def setup_git(*arguments):
        return subprocess.run(
            ["/usr/bin/git", "-C", str(repo), *arguments],
            capture_output=True,
            check=True,
            timeout=10,
        ).stdout

    setup_git("init", "--quiet")
    runner, issuer = repo / "runner.txt", repo / "issuer.txt"
    runner.write_bytes(b"inert runner\x00\xff\n")
    issuer.write_bytes(b"inert issuer\n")
    setup_git("add", "--", "runner.txt", "issuer.txt")
    setup_git(
        "-c",
        "user.name=Source fixture",
        "-c",
        "user.email=fixture@example.invalid",
        "commit",
        "--quiet",
        "-m",
        "Inert source",
    )
    expected_head = setup_git("rev-parse", "HEAD").decode().strip()
    expected_tree = setup_git("write-tree").decode().strip()
    (repo / "ignored-untracked.txt").write_text("not part of the pinned source")

    git = source_pilot["PilotSourceGit"]()
    filesystem = source_pilot["PilotSourceFilesystem"]()
    assert git.tracked_status(repo) == b""
    assert git.head_tree(repo) == (expected_head, expected_tree)
    assert filesystem.resolve(runner) == runner.resolve()
    assert filesystem.source_bytes(runner) == b"inert runner\x00\xff\n"
    assert filesystem.source_bytes(issuer) == b"inert issuer\n"
    runner.write_bytes(b"changed tracked content\n")
    assert git.tracked_status(repo) == b" M runner.txt\n"
    assert git.head_tree(repo) == (expected_head, expected_tree)


def test_pilot_private_input_checks_selected_descriptor_and_read_bound(monkeypatch):
    import os
    import runpy
    import stat
    from contextlib import nullcontext
    from unittest.mock import Mock, call

    runner = (
        Path(__file__).resolve().parents[3]
        / "tools/qualification/isolated_grok_pilot.py"
    )
    read_login = runpy.run_path(str(runner))["_read_login"]
    namespace = read_login.__globals__
    path = Path("/fixture/inert-input")
    payload = b"fixture" + b"x" * (65536 - len(b"fixture"))
    info = os.stat_result(
        (stat.S_IFREG | 0o600, 11, 12, 1, 501, 0, len(payload), 0, 0, 0)
    )
    custody = Mock()
    filesystem = custody.filesystem
    stream = custody.stream
    fd = 17
    stream.fileno.return_value = fd
    stream.read.return_value = payload
    filesystem.open_read_path.return_value = fd
    filesystem.reader.return_value = nullcontext(stream)
    filesystem.descriptor_info.return_value = info
    filesystem.path_info.return_value = info
    monkeypatch.setitem(namespace, "_filesystem", filesystem)
    monkeypatch.setitem(namespace, "validate_private_path", custody.validate)
    monkeypatch.setitem(namespace, "_check_acl", custody.acl)

    assert read_login(path) == payload
    assert custody.mock_calls == [
        call.validate(path, filesystem=filesystem),
        call.filesystem.open_read_path(path),
        call.filesystem.reader(fd),
        call.stream.fileno(),
        call.filesystem.descriptor_info(fd),
        call.acl(fd, filesystem=filesystem),
        call.stream.read(65537),
        call.filesystem.path_info(path),
        call.validate(path, filesystem=filesystem),
    ]

    for invalid in (b"", payload + b"x"):
        custody.reset_mock()
        stream.read.return_value = invalid
        with pytest.raises(LedgerError, match="owner-authorized login custody"):
            read_login(path)
        stream.read.assert_called_once_with(65537)
        custody.validate.assert_called_once_with(path, filesystem=filesystem)

    custody.reset_mock()
    stream.read.return_value = payload
    stat_fields = list(info)
    stat_fields[1] += 1
    filesystem.path_info.return_value = os.stat_result(stat_fields)
    with pytest.raises(LedgerError, match="owner-authorized login custody"):
        read_login(path)
    custody.validate.assert_called_once_with(path, filesystem=filesystem)


def test_product_issuer_and_exclusion_consumers_have_fixed_entry_points():
    import ast
    import runpy
    import tomllib

    repo = Path(__file__).resolve().parents[3]
    package = repo / "packages" / "aitm-usage"
    runner = repo / "tools" / "qualification" / "isolated_grok_pilot.py"
    issuer = package / "src" / "aitm_usage" / "_isolated_qualification.py"
    assert callable(runpy.run_path(str(runner))["main"])
    private_symbols = {
        "_isolated_qualification",
        "_install_isolated_profile",
        "_prepare_isolated_issuer",
    }
    excluded = {".git", ".venv", "tests", "node_modules", ".scratch", "build", "dist"}
    imports, activation_calls, prepare_calls = [], [], []
    consumers, confirmation_calls, recorder_calls = [], [], []
    for path in sorted(repo.rglob("*.py")):
        if excluded.intersection(path.relative_to(repo).parts) or path.is_symlink():
            continue
        module = ast.parse(path.read_bytes())
        parents = {
            child: parent
            for parent in ast.walk(module)
            for child in ast.iter_child_nodes(parent)
        }

        def enclosing_function(node):
            while node in parents:
                node = parents[node]
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    return node.name
            return "<module>"

        for node in ast.walk(module):
            if isinstance(node, (ast.Import, ast.ImportFrom)) and any(
                symbol in ast.unparse(node) for symbol in private_symbols
            ):
                imports.append(path)
            if isinstance(node, ast.Constant) and type(node.value) is str:
                assert not any(symbol in node.value for symbol in private_symbols)
            if isinstance(node, ast.Call):
                name = getattr(node.func, "id", getattr(node.func, "attr", None))
                if name == "_install_isolated_profile":
                    activation_calls.append(path)
                elif name == "_prepare_isolated_issuer":
                    prepare_calls.append(path)
                elif name == "_confirm_live_exclusion":
                    confirmation_calls.append((path.name, enclosing_function(node)))
                elif name == "_record_live_exclusion":
                    recorder_calls.append((path.name, enclosing_function(node)))
            if isinstance(node, ast.ExceptHandler) and any(
                isinstance(item, ast.Attribute)
                and item.attr == "decision"
                and isinstance(item.ctx, ast.Load)
                for item in ast.walk(node)
            ):
                consumers.append((path.name, enclosing_function(node)))
            if (
                path != issuer
                and isinstance(node, ast.Attribute)
                and node.attr in private_symbols
            ):
                pytest.fail("Private issuer reflection outside its defining module")
    assert imports == [runner]
    assert activation_calls == [runner]
    assert prepare_calls == [runner]
    assert sorted(consumers) == [
        ("monitor_journal.py", "prepare"),
        ("monitor_scope.py", "_confirm_live_exclusion"),
    ]
    assert confirmation_calls == [
        ("monitor_journal.py", "_record_live_exclusion"),
        ("monitor_journal.py", "_record_live_exclusion"),
    ]
    assert recorder_calls == [("monitor_journal.py", "prepare")]
    for path in repo.rglob("pyproject.toml"):
        if excluded.intersection(path.relative_to(repo).parts):
            continue
        project = tomllib.loads(path.read_text()).get("project", {})
        entry_points = project.get("entry-points", {})
        for group in (
            project.get("scripts", {}),
            project.get("gui-scripts", {}),
            *entry_points.values(),
        ):
            assert all("qualification" not in entry for entry in group.values())


def test_closed_resolver_cannot_copy_the_unpatched_codex_fixture(monkeypatch):
    import os
    import stat
    from contextlib import nullcontext
    from hashlib import sha256
    from io import BytesIO
    from types import SimpleNamespace
    from unittest.mock import Mock

    from aitm_usage import _isolated_qualification as pilot

    data = b"exact installed image"
    expected_stat = os.stat_result(
        (stat.S_IFREG | 0o500, 3, 1, 1, 501, 0, len(data), 0, 0, 0)
    )

    class ExecutableBytes(BytesIO):
        def fileno(self):
            return 3

    binary = Path("/fixture/unqualified")
    resolve = Mock(return_value=binary)
    monkeypatch.setattr(Path, "resolve", resolve)
    destination = Path("/fixture/image/wrong")
    digest = sha256(data).hexdigest()
    filesystem = Mock()
    filesystem.open_read_path.return_value = 3
    filesystem.reader.return_value = ExecutableBytes(data)
    filesystem.descriptor_info.return_value = expected_stat
    filesystem.path_info.return_value = expected_stat
    pin = Mock(return_value=nullcontext(SimpleNamespace(fd=5, filesystem=filesystem)))
    monkeypatch.setattr(pilot, "_pin_directory", pin)
    selected = pilot._approved_pilot_tuple(pilot._GROK_DIGEST)
    assert selected == _LiveSourceTuple(
        "grok", "grok-build-macos", "Darwin", "arm64", "1.0.77", 1
    )
    for unqualified in (digest, "0" * 64, "", pilot._GROK_DIGEST.upper()):
        assert pilot._approved_pilot_tuple(unqualified) is None
    with pytest.raises(
        LedgerError, match="Isolated source qualification is unavailable"
    ):
        with pilot._OpenedExecutable.copy(binary, destination):
            pytest.fail("Unqualified binary could be copied")
    resolve.assert_called_once_with(strict=True)
    pin.assert_called_once_with(destination.parent)
    filesystem.open_read_path.assert_called_once_with(binary)
    filesystem.reader.assert_called_once_with(3)
    filesystem.descriptor_info.assert_called_once_with(3)
    filesystem.path_info.assert_called_once_with(binary)
    filesystem.create_readonly_executable_at.assert_not_called()


def test_signed_supersession_invalidates_the_prior_generation(installed_policy):
    from aitm_usage import _isolated_qualification as pilot

    native, writer, issuer, activate, _, sign = installed_policy
    activate()
    locator = native.locator()
    scope = ScopeState(writer)
    old = scope.read_source(SOURCE, locator)
    profile = writer._live_profile
    (installation,) = profile.installations
    assert profile.current(installation)
    proposal = issuer.proposal("replace", 2, datetime.now(UTC) + timedelta(minutes=2))
    pilot._install_isolated_profile(issuer, proposal, sign(proposal))
    assert writer._live_profile.generation != profile.generation
    assert not profile.current(installation)
    assert writer._live_profile.current(installation)
    with pytest.raises(_LiveSourceUnavailable):
        scope.view(old)
    assert scope.read_source(SOURCE, locator).observations


def test_currentness_preserves_cancellation(installed_policy, monkeypatch):
    from aitm_usage import _isolated_qualification as pilot

    native, writer, _, activate, _, _ = installed_policy
    activate()
    journal = RoutingJournal(writer, ScopeState(writer))
    prepared = journal.prepare(SOURCE, native.locator())
    assert prepared.candidates
    before = _durable(journal, native)

    def cancelled(*_):
        raise KeyboardInterrupt

    monkeypatch.setattr(pilot, "_read_private", cancelled)
    with pytest.raises(KeyboardInterrupt):
        journal.reserve_batch(prepared)
    assert _durable(journal, native) == before


def test_revocation_is_terminal_and_writer_thread_is_private(
    installed_policy, monkeypatch
):
    from aitm_usage import _isolated_qualification as pilot

    native, writer, issuer, activate, revoke, sign = installed_policy
    proof = activate()
    assert type(proof) is pilot._InstallationProof
    current = writer._live_profile.current
    assert current(proof)
    other = pilot.get_ident() + 1
    with monkeypatch.context() as observer:
        observer.setattr(pilot, "get_ident", lambda: other)
        assert current(proof) is False
    revoke()
    next_proposal = issuer.proposal(
        "replace", 3, datetime.now(UTC) + timedelta(minutes=2)
    )
    with pytest.raises(LedgerError):
        pilot._install_isolated_profile(issuer, next_proposal, sign(next_proposal))
    with pytest.raises(_LiveSourceUnavailable):
        ScopeState(writer).read_source(SOURCE, native.locator())


@pytest.mark.parametrize(
    "mutation", ["outside", "not-sibling", "duplicate-id", "capture"]
)
def test_pilot_layout_refuses_unisolated_roots(monkeypatch, mutation):
    from types import SimpleNamespace

    from aitm_usage import _isolated_qualification as pilot

    parent = Path("/fixture")
    paths = [
        parent / name
        for name in ("control", "provider", "workspace", "image", "capture")
    ]
    if mutation == "outside":
        paths[2] = Path("/outside/workspace")
    elif mutation == "not-sibling":
        paths[2] = paths[1] / "workspace"
    elif mutation == "capture":
        paths[4] = paths[2] / "capture"
    observations = {
        str(path): SimpleNamespace(path=str(path), identity=(1, index))
        for index, path in enumerate(paths)
    }
    if mutation == "duplicate-id":
        observations[str(paths[4])].identity = observations[str(paths[0])].identity
    monkeypatch.setattr(
        pilot, "_directory", lambda path, *, private: observations[path]
    )
    with pytest.raises(LedgerError, match="qualification is unavailable"):
        pilot._PilotLayout.create(*paths)


def test_pilot_layout_revalidates_directory_identity_and_session_segment(monkeypatch):
    from types import SimpleNamespace

    from aitm_usage import _isolated_qualification as pilot

    parent = Path("/fixture")
    paths = tuple(
        parent / name
        for name in ("control", "provider", "workspace", "image", "capture")
    )
    observations = {
        str(path): SimpleNamespace(path=str(path), identity=(1, index))
        for index, path in enumerate(paths)
    }
    monkeypatch.setattr(
        pilot, "_directory", lambda path, *, private: observations[path]
    )
    layout = pilot._PilotLayout.create(*paths)
    for unsafe_session in ("", ".", "..", "nested/session"):
        with pytest.raises(LedgerError, match="qualification is unavailable"):
            layout.native_session(unsafe_session)
    layout.check()
    observations[str(layout.capture)].identity = (2, 7)
    with pytest.raises(LedgerError, match="qualification is unavailable"):
        layout.check()


@pytest.mark.parametrize("mutation", ["type", "size", "digest"])
def test_executable_copy_refuses_unstable_input_without_creating_image(
    monkeypatch, mutation
):
    import stat
    from contextlib import nullcontext
    from hashlib import sha256
    from io import BytesIO
    from types import SimpleNamespace
    from unittest.mock import Mock

    from aitm_usage import _isolated_qualification as pilot

    class Candidate(BytesIO):
        def fileno(self):
            return 20

        def seek(self, offset, whence=0):
            if mutation == "digest" and offset == 0:
                super().seek(0)
                self.write(b"other")
            return super().seek(offset, whence)

    source = Mock()
    resolved = Path("/fixture/candidate")
    source.resolve.return_value = resolved
    target = Path("/fixture/image/candidate")
    raw = b"image"
    mode = stat.S_IFDIR if mutation == "type" else stat.S_IFREG
    info = SimpleNamespace(
        st_mode=mode, st_size=6 if mutation == "size" else len(raw), st_ino=7, st_dev=1
    )
    filesystem = SimpleNamespace(
        reader=Mock(return_value=nullcontext(Candidate(raw))),
        open_read_path=Mock(return_value=20),
        descriptor_info=Mock(return_value=info),
        path_info=Mock(return_value=info),
        create_readonly_executable_at=Mock(),
    )
    pin = SimpleNamespace(fd=5, filesystem=filesystem)
    monkeypatch.setattr(pilot, "_pin_directory", lambda path: nullcontext(pin))
    approval = Mock(return_value=object())
    monkeypatch.setattr(pilot, "_approved_pilot_tuple", approval)
    with pytest.raises(LedgerError, match="qualification is unavailable"):
        with pilot._OpenedExecutable.copy(source, target):
            pytest.fail("unverified executable was staged")
    source.resolve.assert_called_once_with(strict=True)
    filesystem.open_read_path.assert_called_once_with(resolved)
    filesystem.create_readonly_executable_at.assert_not_called()
    if mutation == "digest":
        approval.assert_called_once_with(sha256(raw).hexdigest())


@pytest.mark.parametrize("mutation", ["descriptor", "digest"])
def test_opened_image_revokes_custody_after_descriptor_or_bytes_change(
    installed_policy, mutation
):
    import stat

    _, _, issuer, _, _, _ = installed_policy
    image = issuer._image
    if mutation == "descriptor":
        image.filesystem.descriptor_info(image.stream.fileno()).st_mode = (
            stat.S_IFREG | 0o700
        )
    else:
        image.stream.seek(0)
        image.stream.write(b"changed contents")
    with pytest.raises(LedgerError, match="qualification is unavailable"):
        image.check()


@pytest.mark.parametrize(
    "mutation", ["platform", "wrong-image", "missing-capture", "changed-capture"]
)
def test_installation_witness_refuses_missing_or_changed_host_facts(
    installed_policy, monkeypatch, mutation
):
    from dataclasses import replace
    from types import SimpleNamespace

    from aitm_usage import _isolated_qualification as pilot

    _, _, issuer, _, _, _ = installed_policy
    layout, image, closure = issuer._layout, issuer._image, issuer._closure
    monkeypatch.setattr(
        pilot,
        "platform",
        SimpleNamespace(
            system=lambda: "Linux" if mutation == "platform" else "Darwin",
            machine=lambda: "arm64",
        ),
    )
    if mutation == "wrong-image":
        image = replace(image, path=layout.control / "candidate")
    if mutation in ("missing-capture", "changed-capture"):
        read = pilot._read_private
        monkeypatch.setattr(
            pilot,
            "_read_private",
            lambda pin, name: (
                (None if mutation == "missing-capture" else b"changed")
                if name == "usage.json"
                else read(pin, name)
            ),
        )
    with pytest.raises(LedgerError, match="qualification is unavailable"):
        pilot._collect_host_installation(layout, image, closure)


@pytest.mark.parametrize("public", [b"", b"ssh-rsa " + b"x" * 68, b"ssh-ed25519 short"])
def test_owner_proof_accepts_only_expected_signing_key_wire_shape(public):
    from aitm_usage import _isolated_qualification as pilot

    with pytest.raises(LedgerError, match="qualification is unavailable"):
        pilot._public_signer(public)


@pytest.mark.parametrize("mutation", ["expiry", "disputed-publication"])
def test_issuer_keeps_activation_uncommitted_when_publication_fails(
    installed_policy, monkeypatch, mutation
):
    from unittest.mock import Mock

    from aitm_usage import _isolated_qualification as pilot

    _, writer, issuer, _, _, sign = installed_policy
    valid_until = datetime.now(UTC) + timedelta(minutes=5)
    payload = issuer.proposal("activate", 1, valid_until)
    publish = Mock(return_value=False)
    monkeypatch.setattr(pilot, "_publish", publish)
    if mutation == "expiry":
        monkeypatch.setattr(pilot, "monotonic", Mock(side_effect=[0.0, 600.0]))
    with pytest.raises(LedgerError, match="qualification is unavailable"):
        pilot._install_isolated_profile(issuer, payload, sign(payload))
    assert issuer._generation == 0
    assert writer._live_profile is None
    assert publish.call_count == (0 if mutation == "expiry" else 1)


def test_issuer_refuses_stale_host_witness(installed_policy, monkeypatch):
    from aitm_usage import _isolated_qualification as pilot

    _, writer, _, activate, _, _ = installed_policy
    installed = activate()
    assert writer._live_profile.current(installed)
    monkeypatch.setattr(
        pilot, "_collect_host_installation", lambda *_: "changed-witness"
    )
    assert not writer._live_profile.current(installed)


@pytest.mark.parametrize("mutation", ["already-installed", "unapproved-image"])
def test_issuer_preparation_requires_fresh_writer_and_verified_image(
    installed_policy, monkeypatch, mutation
):
    from aitm_usage import _isolated_qualification as pilot

    _, writer, issuer, activate, _, _ = installed_policy
    if mutation == "already-installed":
        activate()
    else:
        monkeypatch.setattr(pilot, "_approved_pilot_tuple", lambda _: None)
    with pytest.raises(LedgerError, match="qualification is unavailable"):
        pilot._prepare_isolated_issuer(
            writer,
            issuer._layout,
            issuer._image,
            issuer._closure,
            b"ssh-ed25519 " + b"a" * 68,
        )
