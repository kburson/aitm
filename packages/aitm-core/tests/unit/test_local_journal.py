"""Every case supplies its own disposable journal and independent enrollment."""

import sqlite3
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from threading import Barrier
from types import SimpleNamespace
from uuid import uuid4

import pytest

from aitm_core.local_checks import journal as j


@pytest.fixture
def case(tmp_path, monkeypatch):
    root = tmp_path.resolve()
    monkeypatch.setattr(Path, "home", lambda: pytest.fail("home discovery"))
    for name in ("data", "pin"):
        (root / name).mkdir(mode=0o700)
    project = str(uuid4())
    s = SimpleNamespace(
        project=project,
        repository_id=12,
        target=SimpleNamespace(identity=42),
        fingerprint="a" * 64,
    )
    return j.Journal(root / "data", root / "pin", project), (
        s,
        str(uuid4()),
        "identity",
        "b" * 64,
    )


def receipt(a, passed=False):
    return j.Receipt(challenge=a.challenge, passed=passed, evidence="c" * 64)


@pytest.mark.parametrize("passed", [False, True])
def test_restart_and_read_only_replay(case, passed):
    store, args = case
    store.create()
    a = store.reserve(*args)
    result = receipt(a, passed)
    assert store.finish(a, result) == j.Disposition(result, replay=False)
    restart = j.Journal(store.root, store.enrollment, store.project)

    def state():
        return [
            (p, p.stat().st_mtime_ns, p.read_bytes())
            for d in (store.root, store.enrollment)
            for p in d.iterdir()
        ]

    before = state()
    for op in (restart.verify, restart.verify, restart.reserve):
        assert op(*args) == j.Disposition(result, replay=True)
    assert state() == before
    with pytest.raises(j.Hold):
        restart.finish(a, receipt(a, not passed))
    with pytest.raises(j.Hold):
        restart.create()


def test_competing_claims(case):
    store, args = case
    store.create()
    barrier = Barrier(2)

    def run(_):
        barrier.wait()
        try:
            return store.reserve(*args)
        except j.Hold:
            return None

    with ThreadPoolExecutor(2) as pool:
        wins = [a for a in pool.map(run, range(2)) if a]
    assert len(wins) == 1
    store.finish(wins[0], receipt(wins[0]))


@pytest.mark.parametrize("executed", [False, True])
def test_interrupted(case, executed):
    store, args = case
    store.create()
    attempt = store.reserve(*args)
    if executed:
        receipt(attempt)
    for op in (store.reserve, store.verify):
        with pytest.raises(j.Hold, match="uncertain"):
            op(*args)


def test_binding(case):
    store, args = case
    store.create()
    a = store.reserve(*args)
    s, cycle, check, spec = args
    store.finish(a, receipt(a))
    other = store.reserve(s, str(uuid4()), check, spec)
    assert other.challenge != a.challenge
    with pytest.raises(j.Hold):
        store.finish(other, receipt(a))
    with pytest.raises(j.Hold):
        store.reserve(s, cycle, check, "d" * 64)
    s.fingerprint = "e" * 64
    for op in (store.verify, store.reserve):
        with pytest.raises(j.Hold):
            op(*args)
    s.project = str(uuid4())
    with pytest.raises(j.Hold):
        store.reserve(*args)
    with pytest.raises(j.Hold):
        j.Journal(store.root, store.enrollment, s.project).reserve(*args)


@pytest.mark.parametrize("member", ["root", "enrollment"])
def test_never_discover_or_replace(case, member):
    store, args = case
    with pytest.raises(TypeError):
        j.Journal()
    for op in (store.verify, store.reserve):
        with pytest.raises(j.Hold):
            op(*args)
    assert not list(store.root.iterdir()) and not list(store.enrollment.iterdir())
    store.create()
    (file,) = getattr(store, member).iterdir()
    file.unlink()
    for op in (store.verify, store.reserve):
        with pytest.raises(j.Hold):
            op(*args)
    with pytest.raises(j.Hold):
        store.create()
    assert not file.exists()


@pytest.mark.parametrize(
    "change",
    [
        "relative",
        "symlink",
        "git",
        "mode",
        "alias",
        "absent",
        "linked-file",
        "sidecar",
        "hardlink",
        "public-file",
    ],
)
def test_path_refusals(case, change):
    store, args = case
    root = store.root
    if change == "relative":
        root = Path("data")
    if change == "alias":
        root = store.enrollment
    if change == "symlink":
        root = root.parent / "alias"
        root.symlink_to(store.root)
    if change == "git":
        (root / ".git").touch()
    if change == "mode":
        root.chmod(0o755)
    if change == "absent":
        root.rmdir()
    if change in ("linked-file", "sidecar", "hardlink", "public-file"):
        store.create()
        (file,) = root.iterdir()
        alt = root.parent / "other"
        if change == "linked-file":
            file.rename(alt)
            file.symlink_to(alt)
        if change == "sidecar":
            Path(str(file) + "-journal").symlink_to(alt)
        if change == "hardlink":
            alt.hardlink_to(file)
        if change == "public-file":
            file.chmod(0o644)
        with pytest.raises(j.Hold):
            store.reserve(*args)
    else:
        with pytest.raises(j.Hold):
            j.Journal(root, store.enrollment, store.project).create()


@pytest.mark.parametrize("damage", ["restore", "schema", "version", "delete", "pin"])
def test_history_loss(case, damage):
    store, args = case
    store.create()
    (db,) = store.root.iterdir()
    (pin,) = store.enrollment.iterdir()
    before = db.read_bytes(), pin.read_bytes()
    a = store.reserve(*args)
    store.finish(a, receipt(a))
    if damage == "restore":
        db.write_bytes(before[0])
    elif damage == "pin":
        pin.write_bytes(before[1])
    else:
        with closing(sqlite3.connect(db)) as c, c:
            c.execute(
                dict(
                    schema="DROP TABLE results",
                    version="PRAGMA user_version=23",
                    delete="DELETE FROM results",
                )[damage]
            )
    for op in (store.verify, store.reserve):
        with pytest.raises(j.Hold):
            op(*args)


def test_missing_claim_and_input_validation(case):
    store, args = case
    store.create()
    with pytest.raises(j.Hold):
        store.verify(*args)
    s, cycle, check, spec = args
    for bad in [
        (s, "bad", check, spec),
        (s, cycle, "command", spec),
        (s, cycle, check, "secret"),
    ]:
        with pytest.raises(j.Hold):
            store.reserve(*bad)
    assert isinstance(store.reserve(*args), j.Attempt)


@pytest.mark.parametrize("field", ["repository_id", "issue", "check"])
def test_independent_keys(case, field):
    store, args = case
    store.create()
    first = store.reserve(*args)
    s, cycle, check, spec = args
    if field == "repository_id":
        s.repository_id += 1
    elif field == "issue":
        s.target.identity += 1
    else:
        check = "core-unit"
    second = store.reserve(s, cycle, check, spec)
    assert first.key != second.key and first.challenge != second.challenge


@pytest.mark.parametrize("field", ["repository_id", "issue", "fingerprint"])
def test_reject_untrusted_payload(case, field):
    store, args = case
    store.create()
    s = args[0]
    if field == "issue":
        s.target.identity = False
    else:
        setattr(s, field, "raw payload")
    with pytest.raises(j.Hold):
        store.reserve(*args)
    assert b"raw payload" not in next(store.root.iterdir()).read_bytes()


def test_unknown_receipt_fields_and_duplicate_finish(case):
    store, args = case
    store.create()
    a = store.reserve(*args)
    with pytest.raises(j.Hold):
        store.finish(a, dict(**receipt(a).model_dump(), output="raw payload"))
    store.finish(a, receipt(a))
    with pytest.raises(j.Hold):
        store.finish(a, receipt(a))
    assert store.verify(*args).receipt == receipt(a)


def test_absent_selection_never_opens_sqlite(case, monkeypatch):
    store, args = case

    def refuse(*a, **kw):
        pytest.fail("unexpected database open")

    monkeypatch.setattr(sqlite3, "connect", refuse)
    for root, pin in [
        (None, store.enrollment),
        (store.root, None),
        (store.root / "missing", store.enrollment),
    ]:
        with pytest.raises(j.Hold):
            j.Journal(root, pin, store.project).verify(*args)
