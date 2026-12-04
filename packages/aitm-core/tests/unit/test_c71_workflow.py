"""Prove the installed split publishes one atomic batch through separate endpoints."""

import os
import sys
from dataclasses import replace
from hashlib import sha256
from json import dumps, loads
from subprocess import CompletedProcess
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from typer.testing import CliRunner

from aitm_core.cli import bind, lifecycle
from aitm_core.cli.app import build_cli
from aitm_core.description import description_path
from aitm_core.events import core_reducers, fold
from aitm_core.services import preflight_policy
from aitm_core.setup import init as bootstrap
from aitm_core.store.git_backend import _record_path
from tests.integration.test_c08 import CODE_REMOTE, PLANNING_REMOTE, configured_settings
from tests.integration.test_c28 import PROFILE
from tests.support.c07 import DEFAULT, PLANNING, WORKFLOW, WORKFLOW_BYTES, installation
from tests.support.c08 import RefreshRepository
from tests.unit.test_c15 import EVENTS, graduated

REFINE = b'[[states]]\nid = "refine"\nlabel = "Shape the work"\n\n'


class SplitRepository(RefreshRepository):
    def __init__(self, root):
        super().__init__(root)
        self.transport = []

    def _run(self, *args, data=None):
        match args:
            case ("rev-parse", "--absolute-git-dir"):
                return CompletedProcess(args, 0, os.fsencode(self.common) + b"\n", b"")
            case ("rev-parse", "--show-toplevel"):
                return CompletedProcess(args, 0, os.fsencode(self.root) + b"\n", b"")
            case ("ls-tree", "-r", "--full-tree", "--name-only", "-z", tree):
                names = b"".join(
                    name.encode() + b"\0" for name in sorted(self.trees[tree])
                )
                return CompletedProcess(args, 0, names, b"")
            case ("update-ref", "--no-deref", ref, new, old) if ref == PLANNING:
                result = super()._run(*args, data=data)
                if result.returncode == 0:
                    self.transport.append(("local-cas", old, new))
                return result
            case ("push", "--porcelain", lease, "--", endpoint, update):
                result = super()._run(*args, data=data)
                self.transport.append(
                    (
                        "push",
                        endpoint,
                        lease,
                        update,
                        self.refs[PLANNING],
                        result.returncode,
                    )
                )
                return result
            case ("ls-remote", "--refs", "--exit-code", "--", endpoint, ref):
                result = super()._run(*args, data=data)
                if (endpoint, ref) == (self.routes[PLANNING_REMOTE], PLANNING):
                    self.transport.append(("shared-read", result.stdout))
                return result
            case _:
                return super()._run(*args, data=data)


@pytest.fixture
def split_checkout(tmp_path, monkeypatch, request):
    active = True

    def finish():
        nonlocal active
        active = False

    def reject(event, _args):
        if active and event in {
            "subprocess.Popen",
            "os.exec",
            "os.posix_spawn",
            "os.spawn",
            "os.system",
            "os.fork",
            "os.forkpty",
        }:
            raise AssertionError(f"Unexpected process launch during split: {event}")

    sys.addaudithook(reject)
    request.addfinalizer(finish)
    repo = SplitRepository(tmp_path / "local")
    genesis = repo.genesis.revision
    code = repo.create_commit(
        repo.tip_at(DEFAULT),
        {".aitm.toml": configured_settings(genesis).encode(), WORKFLOW: WORKFLOW_BYTES},
        "Configure trusted code policy",
    )
    repo.refs[DEFAULT] = code.revision
    repo.anchor_remote(CODE_REMOTE, DEFAULT)
    repo.anchor_remote(PLANNING_REMOTE, PLANNING)
    anchor = installation(repo, genesis)
    active_installation = replace(
        anchor,
        store=anchor.store.model_copy(update={"planning_remote": PLANNING_REMOTE}),
        code_remote=CODE_REMOTE,
        code_remote_ref=DEFAULT,
    )

    def repository(path, ref):
        assert path.resolve() == repo.root.resolve()
        assert ref in {
            PLANNING,
            "refs/heads/aitm-binding-probe",
            "refs/heads/aitm-lifecycle-probe",
        }
        return repo.at_ref(ref)

    for module in (bind, lifecycle, bootstrap):
        monkeypatch.setattr(module, "Repository", repository)

    def cli(*arguments):
        with monkeypatch.context() as patch:
            patch.chdir(repo.root)
            result = CliRunner().invoke(build_cli(), ["--json", *arguments])
        if not result.stdout:
            raise AssertionError(result.output) from result.exception
        return loads(result.stdout)

    return repo, active_installation, cli


def test_installed_split_publishes_scope_and_invalidations_in_one_commit(
    split_checkout,
    monkeypatch,
):
    repository, installation, cli = split_checkout
    profile = PROFILE.replace(
        b'[[states]]\nid = "plan"', REFINE + b'[[states]]\nid = "plan"'
    )
    profile = profile.replace(b'label = "Design"', b'label = "Aggregate Design"')
    trunk = repository.refs[DEFAULT]
    edited_code = repository.publish(CODE_REMOTE, DEFAULT, {WORKFLOW: profile})
    assert edited_code != trunk
    genesis = loads(graduated())
    genesis["data"]["initial_state"] = {
        "workflow_id": "project",
        "revision": sha256(profile).hexdigest(),
        "state_id": "refine",
        "label": "Shape the work",
    }
    raw = dumps(genesis).encode() + b"\n"
    facts = (
        (
            "core.description.set",
            {
                "title": "Preserve permanent identity",
                "as": "operator",
                "want": "a bound scope",
                "so_that": "delivery can be split",
                "scope": "Original",
                "content_hash": "d" * 64,
            },
        ),
        (
            "core.estimate.set",
            {
                "phase": "refine",
                "agent_hours": 6.0,
                "size": "M",
                "priority": "P1",
            },
        ),
    )
    for sequence, (kind, fact) in enumerate(facts, 2):
        event = genesis | {
            "id": f"seed-{sequence}",
            "type": kind,
            "operation_id": f"seed-{sequence}",
            "sequence": sequence,
            "prior_log_digest": sha256(raw).hexdigest(),
            "data": fact,
        }
        raw += dumps(event).encode() + b"\n"
    shared_seed = repository.publish(PLANNING_REMOTE, PLANNING, {EVENTS: raw})
    admission = preflight_policy(installation)
    assert admission.policy is not None, admission.reason
    bootstrap._record_installation(installation, admission.policy.revision)
    local = repository.root
    bound = cli("bind", "16", "--session", "splitter")
    assert bound["local"] == "completed", bound
    lease = loads(bound["evidence"][0])
    scope = local / "proposed-aggregate-scope.md"
    scope_bytes = "Deliver the two scoped outcomes.\r\nKeep the café detail.\rContinue.\n".encode()
    selected_read = Mock(return_value=scope_bytes)
    monkeypatch.setattr(
        lifecycle, "STATE_FILESYSTEM", SimpleNamespace(read=selected_read)
    )
    before = repository.tip()
    assert before.revision == shared_seed
    pinned = repository.read_blobs(before.tree, (EVENTS,))[EVENTS]
    assert pinned == raw
    leaf = fold(pinned.splitlines(keepends=True), core_reducers()).domains["lifecycle"]
    assert leaf.kind == "story"
    assert leaf.workflow_state.state_id == "refine"
    assert leaf.workflow_state.label == "Shape the work"
    assert leaf.workflow_state.revision == sha256(profile).hexdigest()
    assert leaf.estimates["refine"].agent_hours == 6.0
    assert lease["session"] == "splitter"
    repository.transport.clear()
    reply = cli(
        "split",
        "16",
        "--binding",
        lease["identity"],
        "--generation",
        str(lease["generation"]),
        "--session",
        "splitter",
        "--reason",
        "Oversized",
        "--scope-file",
        str(scope),
    )
    assert reply["local"] == "completed" and reply["publication"] == "verified", reply
    after = repository.tip()
    assert repository.parent(after) == before.revision
    operation = reply["operation_id"]
    receipt = _record_path(operation)
    paths = {EVENTS, description_path(16), receipt}
    prior_files = repository.trees[before.tree]
    new_files = repository.trees[after.tree]
    assert {
        path
        for path in prior_files.keys() | new_files.keys()
        if prior_files.get(path) != new_files.get(path)
    } == paths
    updated = repository.read_blobs(after.tree, tuple(sorted(paths)))
    record = loads(updated[receipt])
    assert record["base"] == before.revision
    assert record["command"]["operation_id"] == operation
    assert updated[EVENTS].startswith(pinned)
    new_events = [loads(row) for row in updated[EVENTS][len(pinned) :].splitlines()]
    assert [event["type"] for event in new_events] == [
        "core.description.set",
        "core.kind.changed",
        "core.state.changed",
    ]
    assert {event["operation_id"] for event in new_events} == {operation}
    selected_read.assert_called_once_with(scope)
    assert scope_bytes in updated[description_path(16)]
    story = fold(updated[EVENTS].splitlines(keepends=True), core_reducers()).domains[
        "lifecycle"
    ]
    assert story.story_id == 16 and story.kind == "epic"
    assert (
        story.workflow_state.state_id == "design"
        and story.workflow_state.label == "Aggregate Design"
    )
    assert story.split.invalidated_estimates == ("refine",)
    assert not story.estimates and story.description.scope == scope_bytes.decode(
        "utf-8"
    )
    endpoint = repository.routes[PLANNING_REMOTE]
    lease_arg = f"--force-with-lease={PLANNING}:{shared_seed}"
    assert repository.pushes == [(PLANNING, lease_arg, after.revision)]
    cas = ("local-cas", before.revision, after.revision)
    push = (
        "push",
        endpoint,
        lease_arg,
        f"{after.revision}:{PLANNING}",
        after.revision,
        0,
    )
    assert repository.transport.count(cas) == repository.transport.count(push) == 1
    push_index = repository.transport.index(push)
    assert repository.transport.index(cas) < push_index
    assert repository.transport[push_index + 1] == (
        "shared-read",
        f"{after.revision}\t{PLANNING}\n".encode(),
    )
    assert repository.refs[DEFAULT] == trunk
    assert repository.remotes[repository.routes[CODE_REMOTE]] == {DEFAULT: edited_code}
    assert repository.remotes[endpoint] == {PLANNING: after.revision}
    assert not any(ref.startswith("refs/aitm/candidates/") for ref in repository.refs)
