"""Qualify the installed Git patch adapter with a separate fixture checkout."""

from aitm_core.store import objects
from tests.unit.test_c24 import ARTIFACT, BASE, CREATE, EDIT, FINAL


def test_git_patch_adapter_preserves_exact_bytes_and_foreign_checkout(
    tmp_path, monkeypatch
):
    foreign = tmp_path / "foreign"
    metadata = foreign / ".git"
    (metadata / "objects").mkdir(parents=True)
    (metadata / "refs" / "heads").mkdir(parents=True)
    (metadata / "HEAD").write_text("ref: refs/heads/trunk\n")
    (metadata / "config").write_text(
        "[core]\nrepositoryformatversion = 0\nbare = false\n"
    )
    author_file = foreign / ARTIFACT
    author_file.parent.mkdir(parents=True)
    author_file.write_bytes(b"unrelated author work\r\n")
    scratch = foreign / "isolated"
    scratch.mkdir()
    before = {
        path.relative_to(foreign): path.read_bytes()
        for path in foreign.rglob("*")
        if path.is_file()
    }
    monkeypatch.setenv("GIT_DIR", str(metadata))
    monkeypatch.setenv("GIT_WORK_TREE", str(foreign))
    monkeypatch.setenv("GIT_INDEX_FILE", str(metadata / "foreign-index"))

    runtime = objects.GitRuntime()
    runtime.apply_patch(scratch.resolve(), ARTIFACT, CREATE)
    assert (scratch / ARTIFACT).read_bytes() == BASE
    runtime.apply_patch(scratch.resolve(), ARTIFACT, EDIT)
    assert (scratch / ARTIFACT).read_bytes() == FINAL

    assert {
        path.relative_to(foreign): path.read_bytes()
        for path in foreign.rglob("*")
        if path.is_file() and not path.is_relative_to(scratch)
    } == before
