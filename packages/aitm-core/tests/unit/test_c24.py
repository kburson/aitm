import os
import stat
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from subprocess import CompletedProcess
from types import SimpleNamespace

import pytest

from aitm_core.reviews import patches
from aitm_core.reviews.patches import validate_patch
from aitm_core.reviews.portable import ReviewError, reconstruct_bundle
from aitm_core.store import objects
from tests.support.bundle_filesystem import MemoryBundleFilesystem

ARTIFACT = ".aitm/design/fixture.md"
BASE = b"original\r\nkeep\r\n"
FINAL = b"reviewed\r\nkeep"
CREATE = (
    f"diff --git a/{ARTIFACT} b/{ARTIFACT}\n"
    f"new file mode 100644\n--- /dev/null\n+++ b/{ARTIFACT}\n@@ -0,0 +1,2 @@\n"
).encode() + b"+original\r\n+keep\r\n"
EDIT = (
    f"diff --git a/{ARTIFACT} b/{ARTIFACT}\n"
    f"--- a/{ARTIFACT}\n+++ b/{ARTIFACT}\n@@ -1,2 +1,2 @@\n"
).encode() + b"-original\r\n-keep\r\n+reviewed\r\n+keep\n\\ No newline at end of file\n"


def digest(data):
    return "sha256:" + sha256(data).hexdigest()


def bundle_bytes():
    files = {}
    identity = f"level: sar\nstory: 2\nartifact_path: {ARTIFACT}\n"
    manifest = (
        f"---\nschema: aitm.review-manifest/v0\n{identity}"
        f"base_digest: {digest(BASE)}\nfinal_digest: {digest(FINAL)}\n"
        "rounds: 2\noutcome: exhausted\n---\nBody\r\n"
    )
    files["review-manifest.md"] = manifest.encode()
    for round_number, before, after in [(1, BASE, FINAL), (2, FINAL, FINAL)]:
        for role, version in (("reviewer", before), ("author", after)):
            patch = (
                f"patch: patch-{round_number:03d}.diff\n" if role == "author" else ""
            )
            response = (
                f"---\nschema: aitm.review-response/v0\n{identity}"
                f"role: {role}\nround: {round_number}\nartifact_digest: {digest(version)}\n"
                f"{patch}finding_ids: []\nanswered_finding_ids: []\n---\nResponse\n"
            )
            files[f"{role}-response-{round_number}.md"] = response.encode()
    for index, patch in enumerate((CREATE, EDIT, b"")):
        files[f"patch-{index:03d}.diff"] = patch
    return files


def write_bundle(root):
    root.mkdir()
    for path, raw in bundle_bytes().items():
        (root / path).write_bytes(raw)
    return root


@pytest.fixture
def bundle(monkeypatch):
    fs = MemoryBundleFilesystem()
    root = Path("/fixture/bundle")
    fs.mkdir(root)
    for path, raw in bundle_bytes().items():
        fs.write(root, path, raw, mode=0o644)

    def apply(work, artifact, patch):
        assert artifact == ARTIFACT and work != root
        previous, revised = {CREATE: (None, BASE), EDIT: (BASE, FINAL)}[patch]
        existing = fs.files.pop(work / artifact, None)
        assert (existing.data if existing else None) == previous
        fs.write(work, artifact, revised, mode=0o644)

    monkeypatch.setattr(
        patches, "GitRuntime", lambda: SimpleNamespace(apply_patch=apply)
    )
    return SimpleNamespace(
        fs=fs,
        root=root,
        reconstruct=lambda: reconstruct_bundle(root, filesystem=fs),
    )


def test_reconstructs_and_retains_original_bytes(bundle):
    before = dict(bundle.fs.files)
    result = bundle.reconstruct()
    assert result.base_bytes == BASE
    assert result.final_bytes == FINAL
    assert [(turn.input_bytes, turn.output_bytes) for turn in result.rounds] == [
        (BASE, FINAL),
        (FINAL, FINAL),
    ]
    assert {item.name: item.raw for item in result.originals} == bundle_bytes()
    assert all(item.raw_digest == digest(item.raw) for item in result.originals)
    assert bundle.fs.files == before


@pytest.mark.parametrize(
    ("name", "original", "replacement", "error"),
    [
        ("review-manifest.md", "manifest/v0", "manifest/v1", "manifest"),
        ("review-manifest.md", "story: 2", "story: '2'", "manifest"),
        ("review-manifest.md", "story: 2", "story: 2\nstory: 2", "manifest"),
        ("review-manifest.md", "rounds: 2", "rounds: 0", "manifest"),
        ("review-manifest.md", ARTIFACT, "../outside.md", "manifest"),
        ("review-manifest.md", ARTIFACT, "/outside.md", "manifest"),
        ("review-manifest.md", digest(BASE), digest(FINAL), "base digest"),
        (
            "review-manifest.md",
            f"final_digest: {digest(FINAL)}",
            f"final_digest: {digest(BASE)}",
            "final digest",
        ),
        ("reviewer-response-1.md", "response/v0", "response/v1", "response"),
        ("reviewer-response-1.md", "role: reviewer", "role: author", "identity"),
        ("reviewer-response-1.md", "story: 2", "story: 3", "identity"),
        ("reviewer-response-2.md", "round: 2", "round: 1", "identity"),
        (
            "reviewer-response-2.md",
            digest(FINAL),
            digest(BASE),
            "reviewer input digest",
        ),
        ("author-response-1.md", digest(FINAL), digest(BASE), "author output digest"),
        ("author-response-1.md", "patch-001.diff", "../patch-001.diff", "patch"),
    ],
)
def test_rejects_invalid_evidence(bundle, name, original, replacement, error):
    source = bundle.root / name
    prior = bundle.fs.files[source]
    bundle.fs.files[source] = replace(
        prior, data=prior.data.replace(original.encode(), replacement.encode())
    )
    with pytest.raises(ReviewError, match=error):
        bundle.reconstruct()


@pytest.mark.parametrize("name", ["patch-002.diff", "author-response-2.md"])
def test_requires_originals(bundle, name):
    del bundle.fs.files[bundle.root / name]
    with pytest.raises(ReviewError, match=name):
        bundle.reconstruct()


def test_refuses_symlink_without_reading_target(bundle):
    link = bundle.root / "patch-000.diff"
    outside = bundle.root.parent / "outside"
    original = bundle.fs.files[link]
    bundle.fs.files[outside] = original
    bundle.fs.files[link] = replace(
        original, info=replace(original.info, mode=stat.S_IFLNK)
    )
    with pytest.raises(ReviewError, match="patch-000"):
        bundle.reconstruct()
    assert bundle.fs.files[outside] == original


def test_refuses_executable_original(bundle):
    path = bundle.root / "patch-000.diff"
    patch = bundle.fs.files[path]
    bundle.fs.files[path] = replace(
        patch, info=replace(patch.info, mode=stat.S_IFREG | 0o755)
    )
    with pytest.raises(ReviewError, match="regular nonexecutable"):
        bundle.reconstruct()


@pytest.mark.parametrize(
    ("patch", "create"),
    [
        (CREATE.replace(b"100644", b"100755"), True),
        (CREATE.replace(b"100644", b"120000"), True),
        (CREATE.replace(ARTIFACT.encode(), b"../escape.md"), True),
        (CREATE.replace(b"+++ b/" + ARTIFACT.encode(), b"+++ b/other.md"), True),
        (CREATE + EDIT, True),
        (EDIT.replace(b"--- a/", b"rename from elsewhere\n--- a/"), False),
        (EDIT.replace(b"@@ -1,2", b"@@ -1,1"), False),
    ],
)
def test_refuses_patch_outside_single_regular_text_edit(patch, create):
    with pytest.raises(ValueError):
        validate_patch(patch, ARTIFACT, create=create)


def test_empty_base_patch_is_invalid(bundle):
    path = bundle.root / "patch-000.diff"
    bundle.fs.files[path] = replace(bundle.fs.files[path], data=b"")
    with pytest.raises(ReviewError, match="patch-000"):
        bundle.reconstruct()


@pytest.mark.parametrize("name", ["patch-003.diff", "reviewer-response-3.md"])
def test_refuses_undeclared_round_artifacts(bundle, name):
    bundle.fs.write(bundle.root, name, b"", mode=0o644)
    with pytest.raises(ReviewError, match="undeclared"):
        bundle.reconstruct()


def test_refuses_a_symlink_as_bundle_root(bundle):
    alias = bundle.root.parent / "alias"
    bundle.fs.write(alias.parent, alias.name, b"", mode=0o644)
    entry = bundle.fs.files[alias]
    bundle.fs.files[alias] = replace(entry, info=replace(entry.info, mode=stat.S_IFLNK))
    with pytest.raises(ReviewError, match="review directory"):
        reconstruct_bundle(f"{alias}/", filesystem=bundle.fs)


def test_git_patch_adapter_sends_exact_bytes_in_an_isolated_environment(
    tmp_path, monkeypatch
):
    selected = tmp_path / "chosen git"
    workspace = tmp_path / "workspace"
    monkeypatch.setenv("GIT_DIR", str(tmp_path / "other"))
    monkeypatch.setenv("HOME", str(tmp_path / "ambient home"))
    profile = objects.GitRuntimeProfile(
        executable=selected, environment={"GIT_WORK_TREE": "/foreign"}
    )

    def run(argv, *, cwd, input, capture_output, check, env):
        assert tuple(argv) == (str(selected), "apply", "--whitespace=nowarn", "--", "-")
        assert cwd == workspace
        assert input == EDIT
        assert capture_output and not check
        assert env == {
            "PATH": os.environ.get("PATH", os.defpath),
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CEILING_DIRECTORIES": str(workspace.parent),
            "LC_ALL": "C",
        }
        return CompletedProcess(argv, 1, b"", b" rejected \xff\n")

    monkeypatch.setattr(objects.subprocess, "run", run)
    with pytest.raises(ValueError, match=f"Git apply rejected {ARTIFACT}: rejected �"):
        objects.GitRuntime(profile).apply_patch(workspace, ARTIFACT, EDIT)
