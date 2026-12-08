"""Seed independent descriptions, ref custody and publication response faults."""

import sys
from dataclasses import dataclass, replace
from pathlib import Path
from subprocess import CompletedProcess
from types import SimpleNamespace

import pytest
from typer.testing import CliRunner

from aitm_core.cli import describe
from aitm_core.cli.app import build_cli
from aitm_core.models.common import RefObservation
from aitm_core.store import fetch
from aitm_core.store.continuity import ContinuityStatus, SharedFrontier
from aitm_core.store.fetch import Freshness, RefreshedViews
from aitm_core.store.installation import Installation
from tests.integration.test_c09 import describe_args
from tests.support.c07 import DEFAULT, PLANNING, installation
from tests.support.planning_repository import DESTINATION, REMOTE
from tests.support.workspace_publication import WorkspaceRepository


class DescriptionRepository(WorkspaceRepository):
    reject_push = False

    def join_worker(self, directory):
        worker = super().join_worker(directory)
        worker.transport = []
        return worker

    def _push_response(self, args, data):
        if not self.reject_push:
            return super()._push_response(args, data)
        command, mode, lease, separator, destination, update = args
        revision, ref = update.split(":", 1)
        expected = self.shared.revision
        assert (command, mode, lease, separator, destination, ref, data) == (
            "push",
            "--porcelain",
            f"--force-with-lease={self.ref}:{expected}",
            "--",
            DESTINATION,
            self.ref,
            None,
        )
        assert revision == self.tip().revision
        self.transport.append(("push", revision))
        self.pushes.append((revision, expected, False))
        self.reject_push = False
        return CompletedProcess(args, 69, b"", b"no push receipt")


@dataclass
class DescriptionWriter:
    installation: Installation
    monkeypatch: pytest.MonkeyPatch
    descriptors: dict[Path, Installation]

    @property
    def repo(self):
        return self.installation.repository

    def arguments(self, scratch, story):
        topology = SimpleNamespace(
            policy=SimpleNamespace(installation=self.installation)
        )
        arguments = describe_args(topology, scratch, story)
        self.descriptors[Path(arguments[-1])] = self.installation
        return arguments

    def invoke(self, scratch):
        with self.monkeypatch.context() as context:
            context.chdir(self.repo.root)
            result = CliRunner().invoke(
                build_cli(), ["--json", "describe", *self.arguments(scratch, 16)]
            )
        if not result.stdout:
            raise AssertionError(result.output) from result.exception
        return result

    def handle(self, scratch, *, story=16):
        with self.monkeypatch.context() as context:
            context.chdir(self.repo.root)
            return describe.handle(("describe",), self.arguments(scratch, story))


@pytest.fixture(name="description_writers")
def c09_writers(tmp_path, monkeypatch):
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
            raise AssertionError(f"Unexpected process launch during C09: {event}")

    sys.addaudithook(guard)

    def setup(files):
        first = DescriptionRepository(tmp_path / "primary", files)
        other = first.join_worker(tmp_path / "second")
        anchors = {}
        descriptors = {}
        for repo in (first, other):
            repo.root.mkdir()
            anchor = installation(repo, repo.genesis.revision)
            anchors[repo.root] = replace(
                anchor,
                store=anchor.store.model_copy(update={"planning_remote": REMOTE}),
            )

        def refresh(request):
            repo = request.installation.repository
            assert anchors[repo.root] is request.installation
            observed = fetch._fetch(repo, REMOTE, PLANNING, "planning")
            assert observed.observation is not None and observed.ref is not None
            assert observed.observation.observed_commit == repo.shared.revision
            _, local = repo.observe_shared()
            assert fetch._cleanup(repo, [observed]) is None
            return RefreshedViews(
                local=RefObservation(ref=DEFAULT, observed_commit=repo.code.revision),
                planning=RefObservation(ref=PLANNING, observed_commit=local.revision),
                shared=SharedFrontier(
                    ContinuityStatus.VERIFIED,
                    repo.genesis.revision,
                    repo.shared.revision,
                    observed.observation,
                    False,
                ),
                code_freshness=Freshness.FRESH,
            )

        def select_repo(root, ref):
            assert ref == PLANNING
            return anchors[root].repository

        def load_installation(repo, store, descriptor):
            anchor = anchors[repo.root]
            assert repo is anchor.repository and store == anchor.store
            assert descriptors[descriptor] is anchor
            return anchor

        monkeypatch.setattr(fetch, "refresh_refs", refresh)
        monkeypatch.setattr(describe, "Repository", select_repo)
        monkeypatch.setattr(describe, "load_installation", load_installation)
        return tuple(
            DescriptionWriter(anchors[repo.root], monkeypatch, descriptors)
            for repo in (first, other)
        )

    yield setup
    active = False
