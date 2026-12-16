import json

import pytest
from test_history import sample

from aitm_history import archive as ar
from aitm_history import intake as a


def prepare():
    d, inv, cross = sample()
    b = a.combine(d, inv, cross)
    return b, ar.pin(b)


def test_replay_idempotent_and_private(tmp_path, monkeypatch):
    monkeypatch.setattr(a, "handoff", lambda *_: ar.dependencies())
    b, p = prepare()
    preview = ar.preview(b, p)
    proof = ar.publish(tmp_path, b, p, preview["manifest"], {}, b"", b"")
    assert proof == ar.publish(tmp_path, b, p, preview["manifest"], {}, b"", b"")
    assert proof == ar.replay(tmp_path, b, p, proof["manifest"])
    assert proof["counts"]["issues"] == 1 and proof["counts"]["eligible"] == 0
    for secret in ["private title", "Timing Log", "issuecomment", "actor_id"]:
        assert secret not in json.dumps(proof)
    old = ar.read(tmp_path, proof["manifest"])
    assert old[0]["number"] == 1
    assert ar.compare(old, old) == dict(added=[], changed=[], missing=[])
    assert ar.compare([], old)["added"] == [1]
    assert ar.compare(old, [])["missing"] == [1]
    assert ar.compare(old, None) == {"coverage": "unknown"}
    assert ar.compare(old, [old[0] | {"title": "correction"}])["changed"] == [1]
    assert ar.read(tmp_path, proof["manifest"]) == old
    (tmp_path / proof["manifest"] / "records.json").chmod(0o600)
    (tmp_path / proof["manifest"] / "records.json").write_text("[]")
    with pytest.raises(ValueError):
        ar.read(tmp_path, proof["manifest"])
    with pytest.raises(ValueError):
        ar.publish(tmp_path, b, p, proof["manifest"], {}, b"", b"")


def test_pins_and_refusals(tmp_path):
    b, p = prepare()
    assert ar.preview(b, p)["capture"] == p
    with pytest.raises(ValueError):
        ar.preview(b, "a" * 64)
    with pytest.raises(ValueError):
        ar.read(tmp_path, "../x")
    with pytest.raises(ValueError):
        ar.publish(tmp_path, b, p, "b" * 64, {}, b"", b"")
    b["comments"].clear()
    with pytest.raises(ValueError):
        ar.preview(b, p)
    with pytest.raises(ValueError):
        ar.preview(b, ar.pin(b))


def test_interrupted_destination(tmp_path, monkeypatch):
    monkeypatch.setattr(a, "handoff", lambda *_: ar.dependencies())
    b, p = prepare()
    pin = ar.preview(b, p)["manifest"]
    (tmp_path / pin).mkdir()
    with pytest.raises(ValueError):
        ar.publish(tmp_path, b, p, pin, {}, b"", b"")
    assert not list((tmp_path / pin).iterdir())


def test_changed_installed_package(monkeypatch):
    b, p = prepare()
    monkeypatch.setitem(a.PACKAGES, "aitm_github", "0" * 64)
    with pytest.raises(ValueError):
        ar.preview(b, p)


def test_story_and_manifest_schema():
    from aitm_history.schema import Manifest, Story

    b, p = prepare()
    manifest, rows = ar._build(b, p)
    Manifest.model_validate(manifest)
    Story.model_validate(rows[0])
    for changes in [
        dict(reasons=["bad"]),
        dict(number="1"),
        dict(coverage="full"),
        dict(actual_seconds=1),
        dict(extra=True),
    ]:
        with pytest.raises(ValueError):
            Story.model_validate(rows[0] | changes)
    with pytest.raises(ValueError):
        Manifest.model_validate(manifest | dict(record_digests=[0]))
