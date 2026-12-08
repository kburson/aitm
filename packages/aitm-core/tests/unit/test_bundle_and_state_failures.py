"""Exercise confined adapter decisions with injected descriptor and path fakes."""

import stat
from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace

import pytest

from aitm_core.store import bundle_filesystem as bundle
from aitm_core.store import state_filesystem as state
from aitm_core.store.workspace_filesystem import ChangedFile


def test_bundle_reader_rejects_use_after_leaving_the_pinned_root(monkeypatch):
    fs = bundle.PosixBundleFilesystem()
    monkeypatch.setattr(fs, "_open_root", lambda _: nullcontext(10))
    with fs.open(Path("capture")) as reader:
        assert reader is not None
    with pytest.raises(ValueError, match="bundle reader is closed"):
        reader.names()


def test_bundle_seals_nested_directories_without_following_a_symlink(monkeypatch):
    fs = bundle.PosixBundleFilesystem()
    chmod_calls = []

    def is_directory(*, follow_symlinks):
        assert not follow_symlinks
        return False

    entries = {
        10: [
            SimpleNamespace(name="nested", is_dir=lambda **_: True),
            SimpleNamespace(name="symlink", is_dir=is_directory),
        ],
        11: [],
    }
    monkeypatch.setattr(
        bundle,
        "os",
        SimpleNamespace(
            scandir=lambda directory: nullcontext(entries[directory]),
            fchmod=lambda *args: chmod_calls.append(args),
        ),
    )
    monkeypatch.setattr(fs, "_open_root", lambda _: nullcontext(10))

    def directory_at(parent, names):
        assert (parent, names) == (10, ("nested",))
        return nullcontext(11)

    monkeypatch.setattr(fs, "_directory_at", directory_at)
    fs.seal(Path("capture"))
    assert chmod_calls == [(11, 0o555), (10, 0o555)]


def test_bundle_discard_stops_when_a_child_directory_changes_identity(monkeypatch):
    fs = bundle.PosixBundleFilesystem()
    original = SimpleNamespace(st_mode=stat.S_IFDIR, identity="original")
    changed = SimpleNamespace(st_mode=stat.S_IFDIR, identity="changed")
    entry = SimpleNamespace(name="nested", stat=lambda **_: original)
    monkeypatch.setattr(
        bundle,
        "os",
        SimpleNamespace(
            scandir=lambda _: nullcontext([entry]),
            fstat=lambda _: changed,
            path=SimpleNamespace(
                samestat=lambda left, right: left.identity == right.identity
            ),
        ),
    )
    monkeypatch.setattr(fs, "_directory_at", lambda *_: nullcontext(11))
    with pytest.raises(ChangedFile, match="changed at nested"):
        fs._remove_contents(10)


@pytest.mark.parametrize("observed", ["hard link", "symlink", "after lock"])
def test_advisory_lock_closes_the_descriptor_and_refuses_unstable_identity(
    observed, monkeypatch
):
    fs = state.PosixStateFilesystem()
    locked, closed = [], []
    opened = SimpleNamespace(
        st_mode=stat.S_IFLNK if observed == "symlink" else stat.S_IFREG,
        st_nlink=2 if observed == "hard link" else 1,
    )
    replaced = SimpleNamespace(st_mode=stat.S_IFREG, st_nlink=1)
    monkeypatch.setattr(
        fs, "_advisory_lock", lambda: (lambda *args: locked.append(args), 1)
    )
    monkeypatch.setattr(
        state,
        "os",
        SimpleNamespace(
            O_RDWR=1,
            O_CREAT=2,
            O_NOFOLLOW=4,
            O_NONBLOCK=8,
            open=lambda *_, **__: 42,
            fstat=lambda _: opened,
            stat=lambda *_, **__: replaced,
            close=closed.append,
            path=SimpleNamespace(samestat=lambda left, right: left is right),
        ),
    )
    match = "changed" if observed == "after lock" else "private regular advisory lock"
    with pytest.raises(state.StateLockUnavailable, match=match), fs.lock_at("owner", 5):
        pytest.fail("untrusted lock granted access")
    assert locked == ([(42, 1)] if observed == "after lock" else [])
    assert closed == [42]


def test_state_read_refuses_symlink_and_nonregular_inputs():
    fs = state.PosixStateFilesystem()
    symlink = SimpleNamespace(is_file=lambda: True, is_symlink=lambda: True)
    directory = SimpleNamespace(is_file=lambda: False)
    assert fs.read_regular_nonsymlink(symlink) is None
    assert fs.read_regular_nonsymlink(directory) is None


@pytest.mark.parametrize("missing_ok", [True, False])
def test_state_remove_distinguishes_idempotent_retry_from_missing_required_record(
    missing_ok, monkeypatch
):
    fs = state.PosixStateFilesystem()

    def unlink():
        raise FileNotFoundError("missing state record")

    path = SimpleNamespace(unlink=unlink)
    monkeypatch.setattr(
        fs, "_sync_directory", lambda _: pytest.fail("nothing was removed")
    )
    reservation = (
        nullcontext()
        if missing_ok
        else pytest.raises(FileNotFoundError, match="missing state record")
    )
    with reservation:
        fs.remove(path, missing_ok=missing_ok)


def test_state_create_preserves_an_existing_symlink(monkeypatch):
    fs = state.PosixStateFilesystem()
    path = SimpleNamespace(is_symlink=lambda: True)

    def link(*_):
        raise FileExistsError("existing symlink")

    monkeypatch.setattr(state, "os", SimpleNamespace(link=link))
    monkeypatch.setattr(fs, "_stage", lambda *_: nullcontext(Path("staged")))
    monkeypatch.setattr(
        fs, "_sync_directory", lambda _: pytest.fail("nothing was written")
    )
    with pytest.raises(FileExistsError, match="existing symlink"):
        fs.create(path, b"proposed bytes")
