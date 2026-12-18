import pytest

from tools.qualification.self_adoption import digest, rehearsal, verify


def test_verification(tmp_path):
    wheel = tmp_path / "core.whl"
    wheel.write_bytes(b"candidate")
    probe = dict(
        python="3.13.9",
        provider="0.2.0",
        modules={"aitm_core": str(tmp_path / "site-packages/core.py")},
    )
    expected = {wheel.name: digest(wheel)}

    def check(**changes):
        verify(
            tmp_path, expected, tmp_path / "site-packages", "3.13.9", probe | changes
        )

    check()
    for change in [
        dict(python="3.12.0"),
        dict(provider="0.1.0"),
        dict(modules={"aitm_core": str(tmp_path / "src/core.py")}),
    ]:
        with pytest.raises(ValueError):
            check(**change)
    wheel.write_bytes(b"changed")
    with pytest.raises(ValueError):
        check()
    expected.clear()
    with pytest.raises(ValueError):
        check()


def test_interruption(tmp_path):
    old = tmp_path / "old"
    new = tmp_path / "new"
    old.touch()
    new.touch()
    rehearsal(tmp_path, old, new)
    assert (tmp_path / "aitm").resolve() == old


def test_usage_capture(tmp_path):
    from tools.qualification.self_adoption import usage_snapshot

    path = tmp_path / "Library/Application Support/aitm-usage"
    path.mkdir(parents=True)
    (path / "data").write_bytes(b"before")
    first = usage_snapshot(tmp_path)
    (path / "data").write_bytes(b"after")
    assert first != usage_snapshot(tmp_path)


def test_failed_install_never_stages_launcher(tmp_path, monkeypatch):
    from tools.qualification import self_adoption as tool

    home = tmp_path / "home"
    old = home / ".local/bin/aitm"
    old.parent.mkdir(parents=True)
    old.write_bytes(b"previous")
    monkeypatch.setattr(tool.Path, "home", lambda: home)
    monkeypatch.setattr(tool.sys, "version_info", (3, 13))
    calls = []
    monkeypatch.setattr(tool, "rehearsal", lambda *args: calls.append(args))

    def command(*args, **kwargs):
        if args[:2] == ("git", "rev-parse"):
            return "a" * 40
        if args[:2] == ("uv", "build"):
            (args[-1] / (kwargs["cwd"].name + ".whl")).touch()
        if args[:3] == ("uv", "pip", "install"):
            raise RuntimeError("installation failed")
        return ""

    monkeypatch.setattr(tool, "run", command)
    with pytest.raises(RuntimeError, match="installation failed"):
        tool.build()
    assert old.read_bytes() == b"previous"
    assert calls == []
    assert not list(home.rglob("manifest.json"))


def test_mid_switch_abort(tmp_path, monkeypatch):
    old = tmp_path / "old"
    new = tmp_path / "new"
    old.touch()
    new.touch()
    stage = tmp_path / ".stage"
    stage.symlink_to(new)

    def abort(self, target):
        assert self.is_symlink()
        raise InterruptedError("interrupted before rename")

    monkeypatch.setattr(type(old), "replace", abort)
    with pytest.raises(InterruptedError, match="before rename"):
        rehearsal(tmp_path, old, new)
    assert (tmp_path / "aitm").samefile(old)
    assert not (tmp_path / "manifest.json").exists()


def test_profile_pair():
    from tools.qualification.self_adoption import verify_profiles

    ids = [str(i) for i in range(14)]
    user = dict(path="aitm.user.toml", guards=ids, workflow="a", digest="1")
    default = dict(path="aitm.default.toml", guards=ids, workflow="a", digest="2")
    verify_profiles(ids, user, default)
    for change in [
        dict(path=user["path"]),
        dict(guards=ids[::-1]),
        dict(guards=ids[:-1]),
        dict(workflow="b"),
        dict(digest=user["digest"]),
    ]:
        with pytest.raises(ValueError):
            verify_profiles(ids, user, default | change)


def test_two_complete_reads():
    from tools.qualification.self_adoption import compare_reads

    baseline = dict(
        choices={"Delivered": "1"},
        observations={"status": dict(value="done", complete=True, version="1")},
    )
    assert compare_reads(baseline, lambda: baseline.copy()) == baseline
    for changed in [
        {},
        dict(choices={"Delivered": "2"}),
        dict(observations={"status": dict(value="done", complete=False, version="1")}),
        dict(observations={"status": dict(value="done", complete=True, version="2")}),
    ]:
        reads = iter([baseline, baseline | changed if changed else {}])
        with pytest.raises(ValueError):
            compare_reads(baseline, lambda: next(reads))
    with pytest.raises(ValueError):
        compare_reads(dict(choices={}, observations={}), lambda: {})


def test_project_scope():
    from tools.qualification.self_adoption import project_owner

    assert project_owner("kburson/aitm", "project", "project") == "kburson"
    with pytest.raises(ValueError):
        project_owner("kburson/aitm", "other", "project")
    with pytest.raises(ValueError):
        project_owner("other/aitm", "project", "project")
