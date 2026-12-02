"""Use the shared seeded workspace for installed lifecycle commands."""

from subprocess import CompletedProcess

import pytest

from aitm_core.cli import lifecycle, trips
from aitm_core.models.operations import story_event_path
from tests.integration.test_c28 import PROFILE
from tests.support.c07 import WORKFLOW


def seed_planning(repo, files):
    previous = repo.tip()
    assert previous == repo.shared
    seeded = repo.create_commit(previous, files, "Fixture lifecycle inputs")
    assert repo.compare_and_swap(seeded.revision, previous.revision)
    repo.shared = seeded
    return seeded


@pytest.fixture(name="lifecycle_worktree")
def lifecycle_workspace(publication_workspace, monkeypatch):
    def setup(files, *, advisory=False):
        fixture = publication_workspace(files)
        repo = fixture.repo
        changes = {WORKFLOW: PROFILE}
        if advisory:
            settings = repo.read_blobs(repo.code.tree, (".aitm.toml",))[".aitm.toml"]
            changes[".aitm.toml"] = settings.replace(
                b'mode = "enforce"', b'mode = "advisory"'
            )
            assert changes[".aitm.toml"] != settings
        repo.code = repo.create_commit(repo.code, changes, "Fixture lifecycle policy")

        def resolve(path, ref):
            assert path == repo.root and ref in {
                "refs/heads/aitm-lifecycle-probe",
                "refs/heads/aitm-trip-probe",
            }
            return repo

        def active_installation(selected):
            assert selected is repo
            return fixture.installation, repo.code.revision

        original_run = repo._run

        def log_revisions(*args, data=None):
            match args:
                case (
                    "log",
                    "--first-parent",
                    "--format=%H",
                    "-S",
                    event_id,
                    revision,
                    "--",
                    path,
                ):
                    assert data is None and path == story_event_path(16)
                    assert event_id == "fixture-admission:admitted:16"
                    needle = event_id.encode()
                    matches = []
                    for commit in repo._lineage(revision):
                        current = repo.read_tree(commit)
                        prior = repo.parent(current)
                        current_raw = (
                            repo.read_blobs(current.tree, (path,))[path] or b""
                        )
                        prior_raw = b""
                        if prior is not None:
                            prior_tree = repo.read_tree(prior).tree
                            prior_raw = (
                                repo.read_blobs(prior_tree, (path,))[path] or b""
                            )
                        if current_raw.count(needle) != prior_raw.count(needle):
                            matches.append(commit)
                    stdout = "".join(f"{commit}\n" for commit in matches).encode()
                    return CompletedProcess(args, 0, stdout, b"")
                case _:
                    return original_run(*args, data=data)

        monkeypatch.setattr(repo, "_run", log_revisions)
        for route in (lifecycle, trips):
            monkeypatch.setattr(route, "Repository", resolve)
            monkeypatch.setattr(route, "_active_installation", active_installation)
        return fixture

    return setup
