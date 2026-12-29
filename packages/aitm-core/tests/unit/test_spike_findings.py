from json import dumps, loads

import pytest

from aitm_core.findings import verify_disposal, verify_prototype
from tests.support.findings import PROTOTYPE, PROTOTYPE_DIGEST, findings

BASE = "a" * 40
RAW = findings(BASE)


@pytest.fixture
def research(tmp_path):
    directory = tmp_path / ".aitm-prototype-16"
    directory.mkdir()
    script = directory / "prototype"
    script.write_bytes(PROTOTYPE)
    return script


@pytest.mark.parametrize("field", loads(RAW))
@pytest.mark.parametrize("missing", [True, False])
def test_requires_each_finding(research, field, missing):
    row = loads(RAW)
    if missing:
        del row[field]
    else:
        row[field] = "  "
    with pytest.raises(ValueError):
        verify_prototype(research.parents[1], 16, dumps(row).encode(), BASE)


@pytest.mark.parametrize(
    "bad",
    [
        b'{"consumer":"other",' + RAW[1:],
        b"{}",
        b"null",
        b"\xff",
        RAW.replace(BASE.encode(), b"b" * 40),
    ],
)
def test_rejects_ambiguous_or_wrong_input(research, bad):
    with pytest.raises(ValueError):
        verify_prototype(research.parents[1], 16, bad, BASE)


def test_prototype_identity_and_disposal(research, tmp_path):
    digest = verify_prototype(tmp_path, 16, RAW, BASE)
    assert digest == PROTOTYPE_DIGEST
    research.write_bytes(b"changed")
    with pytest.raises(ValueError):
        verify_prototype(tmp_path, 16, RAW, BASE)
    research.unlink()
    with pytest.raises((ValueError, OSError)):
        verify_prototype(tmp_path, 16, RAW, BASE)
    with pytest.raises(ValueError):
        verify_disposal(tmp_path, 16, RAW, BASE, digest)
    research.parent.rmdir()
    verify_disposal(tmp_path, 16, RAW, BASE, digest)
    for wrong in (None, "c" * 64):
        with pytest.raises(ValueError):
            verify_disposal(tmp_path, 16, RAW, BASE, wrong)
    research.parent.symlink_to("missing")
    with pytest.raises(ValueError):
        verify_disposal(tmp_path, 16, RAW, BASE, digest)


def test_cannot_borrow_external_script(research, tmp_path):
    outside = tmp_path / "outside"
    research.rename(outside)
    research.symlink_to(outside)
    with pytest.raises((ValueError, OSError)):
        verify_prototype(tmp_path, 16, RAW, BASE)
    assert outside.read_bytes() == PROTOTYPE


def test_missing_worktree_cannot_prove_cleanup(tmp_path):
    with pytest.raises(ValueError, match="unavailable"):
        verify_disposal(tmp_path / "lost", 16, RAW, BASE, PROTOTYPE_DIGEST)
