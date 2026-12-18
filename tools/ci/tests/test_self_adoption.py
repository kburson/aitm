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
