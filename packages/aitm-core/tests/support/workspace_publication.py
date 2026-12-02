"""Seed ref transport and real workspace files for publication workflows."""

import os
import sys
from dataclasses import dataclass, replace
from json import loads
from pathlib import Path
from subprocess import CompletedProcess

import pytest
from typer.testing import CliRunner

from aitm_core.cli import bind, drafts, sync
from aitm_core.cli.app import build_cli
from aitm_core.models.common import RefObservation
from aitm_core.store import fetch
from aitm_core.store.continuity import ContinuityStatus, SharedFrontier
from aitm_core.store.fetch import Freshness, RefreshedViews
from aitm_core.store.installation import Installation
from tests.support.c07 import DEFAULT, PLANNING, WORKFLOW_BYTES, installation
from tests.support.c21 import AllocatorRepository
from tests.support.planning_repository import DESTINATION, REMOTE


class WorkspaceRepository(AllocatorRepository):
    """Supply exact literal ref observations and retain planning mutations."""

    def __init__(self, root, files):
        if isinstance(files, str):
            # Workspace.verify_binding_worktree reopens the same path and ref.
            assert files == PLANNING
            files = {}
        super().__init__(root, files, workflow=WORKFLOW_BYTES)
        self.transport = []
        self.lost_ack = False

    @property
    def identity(self):
        return f"{self.root.resolve()}:{self.ref}"

    def advance_shared(self, path, raw):
        self.shared = self._commit(self.shared, {path: raw}, "Independent shared edit")

    def _push_response(self, args, data):
        self.transport.append(("push", args[-1].split(":", 1)[0]))
        response = super()._push_response(args, data)
        if self.lost_ack:
            assert response.returncode == 0
            self.lost_ack = False
            return CompletedProcess(args, 69, b"", b"accepted push, lost receipt")
        return response

    def _run(self, *args, data=None):
        def ok(stdout=b""):
            return CompletedProcess(args, 0, stdout, b"")

        match args:
            case ("rev-parse", "--show-toplevel" | "--absolute-git-dir"):
                return ok(os.fsencode(self.root) + b"\n")
            case ("ls-tree", "-r", "--full-tree", "--name-only", "-z", tree):
                return ok(
                    b"".join(name.encode() + b"\0" for name in sorted(self.trees[tree]))
                )
            case ("ls-remote", "--refs", "--exit-code", "--", endpoint, ref) if (
                endpoint,
                ref,
            ) == (DESTINATION, PLANNING):
                assert data is None
                self.transport.append(("observe", self.shared.revision))
                return ok(f"{self.shared.revision}\t{ref}\n".encode())
            case (
                "-c",
                "fetch.prune=false",
                "-c",
                "fetch.pruneTags=false",
                "fetch",
                "--no-tags",
                "--no-recurse-submodules",
                "--no-write-fetch-head",
                "--no-auto-maintenance",
                "--refmap=",
                "--",
                endpoint,
                update,
            ):
                source, _, destination = update.partition(":")
                assert data is None and endpoint == DESTINATION
                assert source == f"+{self.ref}"
                assert destination.startswith("refs/aitm/candidates/planning-")
                assert destination not in self.outbound
                self.outbound[destination] = self.shared.revision
                return ok()
            case ("symbolic-ref", "-q", ref) if ref.startswith(
                "refs/aitm/candidates/planning-"
            ):
                return CompletedProcess(args, 1, b"", b"")
            case ("update-ref", "--no-deref", "-d", ref, expected) if ref.startswith(
                "refs/aitm/candidates/planning-"
            ):
                assert data is None and self.outbound.pop(ref) == expected
                return ok()
            case _:
                return super()._run(*args, data=data)


@dataclass
class PublicationWorkspace:
    repo: WorkspaceRepository
    installation: Installation
    anchor: Path
    descriptor: Path

    def cli(self, root, *arguments):
        assert root == self.repo.root
        result = CliRunner().invoke(build_cli(), ["--json", *arguments])
        if not result.stdout:
            raise AssertionError(result.output) from result.exception
        return loads(result.stdout)


@pytest.fixture(name="publication_workspace")
def workspace_publication(tmp_path, monkeypatch):
    active = True

    def guard(event, _args):
        if active and event in {
            "subprocess.Popen",
            "os.exec",
            "os.posix_spawn",
            "os.spawn",
            "os.system",
            "os.fork",
            "os.forkpty",
        }:
            raise AssertionError(
                f"Unexpected process launch during workspace tests: {event}"
            )

    sys.addaudithook(guard)

    def setup(files):
        root = tmp_path / "writer"
        root.mkdir()
        repo = WorkspaceRepository(root, files)
        anchor = installation(repo, repo.genesis.revision)
        anchor = replace(
            anchor, store=anchor.store.model_copy(update={"planning_remote": REMOTE})
        )
        anchor_file = tmp_path / "anchor.json"
        anchor_file.write_text(anchor.store.model_dump_json())
        descriptor = tmp_path / "installation.json"
        descriptor.write_text(
            '{"code_repository":"fixture-code","planning_repository":"fixture-records",'
            '"bootstrap_source":"explicit-default"}'
        )

        def view(observation):
            shared = SharedFrontier(
                ContinuityStatus.VERIFIED,
                repo.genesis.revision,
                repo.shared.revision,
                observation,
                False,
            )
            return RefreshedViews(
                local=RefObservation(ref=DEFAULT, observed_commit=repo.code.revision),
                planning=RefObservation(
                    ref=PLANNING, observed_commit=repo.tip().revision
                ),
                shared=shared,
                code_freshness=Freshness.FRESH,
            )

        def refresh(request):
            assert request.installation is anchor
            fetched = fetch._fetch(repo, REMOTE, PLANNING, "planning")
            assert fetched.ref is not None and fetched.observation is not None
            assert fetched.observation.observed_commit == repo.shared.revision
            repo.observe_shared()
            assert fetch._cleanup(repo, [fetched]) is None
            return view(fetched.observation)

        def cached(request):
            assert request.installation is anchor
            return view(
                RefObservation(
                    ref=PLANNING, remote=REMOTE, observed_commit=repo.shared.revision
                )
            )

        def select_repo(path, ref):
            assert path == root and ref in {
                PLANNING,
                "refs/heads/aitm-binding-probe",
                "refs/heads/aitm-entity-probe",
                "refs/heads/aitm-sync-probe",
            }
            return repo

        def active_installation(selected):
            assert selected is repo
            return anchor, repo.code.revision

        def load_installation(selected, store, provided):
            assert selected is repo and store == anchor.store and provided == descriptor
            return anchor

        monkeypatch.setattr(fetch, "refresh_refs", refresh)
        monkeypatch.setattr(fetch, "cached_refs", cached)
        for route in (bind, drafts, sync):
            monkeypatch.setattr(route, "Repository", select_repo)
            monkeypatch.setattr(route, "_active_installation", active_installation)
        monkeypatch.setattr(drafts, "load_installation", load_installation)
        monkeypatch.chdir(root)
        return PublicationWorkspace(repo, anchor, anchor_file, descriptor)

    yield setup
    active = False
