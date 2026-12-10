"""C50 qualification over real installed commands and shared Git stores."""

from contextlib import chdir
from dataclasses import dataclass
from functools import cached_property
from hashlib import sha256
from json import dumps, loads
from pathlib import Path
from unittest.mock import patch

import pytest

from aitm_core.cli import stories, sync
from aitm_core.models.binding import Binding
from aitm_core.models.operations import story_event_path
from aitm_core.services import preflight_policy
from aitm_core.setup.init import _record_installation
from aitm_core.store.git_backend import _record_path
from aitm_core.store.publication import Publisher
from aitm_core.store.remote import LeasedPushStatus
from tests.integration.test_c08 import PLANNING, PLANNING_REMOTE, git, topology
from tests.integration.test_c09 import cloned, describe_args
from tests.integration.test_c61 import _coords, _write, cli
from tests.integration.test_core_walk import _isolated_git
from tests.support.shared_store import SharedStoreFixture
from tests.unit.test_c15 import graduated


@dataclass(frozen=True)
class QualificationReport:
    operations: tuple[str, ...]
    bodies: dict[int, bytes]
    conflicts: dict[str, str]
    recovery: dict[str, str]


def _log(story):
    event = loads(graduated())
    event.update(story=story, id=f"create-{story}", operation_id=f"graduate-{story}")
    event["data"].update(issue=f"local-{story}", source_id=f"draft-{story}")
    return dumps(event).encode() + b"\n"


def _path(story):
    return f".aitm/stories/000/{story}/attachments/work.txt"


def _pair(root, files):
    root.mkdir()
    left = topology.__wrapped__(root)
    for path, data in files.items():
        _write(left.planning / path, data)
    git(left.planning, "add", ".aitm")
    git(left.planning, "commit", "-qm", "Seed C50 inputs")
    git(left.planning, "push", "-q", "origin", f"HEAD:{PLANNING}")
    right = cloned(left, root)
    for worker in (left, right):
        installation = worker.policy.installation
        policy = preflight_policy(installation)
        assert policy.policy, policy
        _record_installation(installation, policy.policy.revision)
    return left, right


def _completed(root, *args):
    result, code = cli(root, *args)
    assert code == 0 and result["local"] == "completed", (args, result)
    return result


def _bind(worker, story):
    result = _completed(
        worker.local,
        "bind",
        story,
        "--session",
        f"writer-{story}",
        "--path",
        _path(story),
    )
    binding = Binding.model_validate_json(result["evidence"][0])
    return (str(story), *map(str, _coords(binding)), "--path", _path(story))


def _shared(worker):
    return Path(git(worker.local, "remote", "get-url", PLANNING_REMOTE))


def _tip(worker):
    return git(_shared(worker), "rev-parse", PLANNING)


def _read(worker, tip, *paths):
    repo = worker.policy.installation.repository
    return repo.read_blobs(repo.read_tree(tip).tree, paths)


def _replay_disjoint_syncs(root):
    stories = (16, 17)
    left, right = _pair(root, {story_event_path(n): _log(n) for n in stories})
    left_args, right_args = _bind(left, 16), _bind(right, 17)
    _write(left.local / _path(16), b"Left edit\n")
    _write(right.local / _path(17), b"Right edit\n")
    before = _tip(left)
    push = Publisher._push
    attempts = []
    competing_operations = []

    def after_competing_sync(publisher, candidate, expected):
        if not attempts:
            assert expected == before
            competing = _completed(right.local, "sync", *right_args)
            assert competing["publication"] == "verified", competing
            competing_operations.append((competing["operation_id"], _tip(right)))
        else:
            assert expected == competing_operations[0][1] != before
        outcome = push(publisher, candidate, expected)
        attempts.append(outcome)
        return outcome

    with chdir(left.local), patch.object(Publisher, "_push", after_competing_sync):
        result = sync.handle(("sync",), left_args)

    assert (result.local, result.publication) == ("completed", "verified"), result
    assert attempts == [LeasedPushStatus.REJECTED, LeasedPushStatus.ACKNOWLEDGED]
    ((competing_operation, competing_tip),) = competing_operations
    tip = _tip(left)
    assert tip != competing_tip
    git(right.local, "fetch", "-q", PLANNING_REMOTE, PLANNING)
    assert git(right.local, "rev-parse", f"{tip}^") == competing_tip
    assert git(right.local, "rev-list", "--count", f"{before}..{tip}") == "2"

    operations = (competing_operation, result.operation_id)
    records = [_record_path(identity) for identity in operations]
    bodies = [_path(story) for story in stories]
    retained = _read(right, tip, *records, *bodies)
    for path, identity in zip(records, operations, strict=True):
        command = loads(retained[path])["command"]
        assert (command["operation_id"], command["local"]) == (identity, "completed")
    return operations, {story: retained[_path(story)] for story in stories}


def _compete(root, kind):
    from tests.integration.test_c08 import DEFAULT, commit_file

    left, right = _pair(root, {story_event_path(n): _log(n) for n in (16, 17)})
    related = kind == "related"
    args = None if related else _bind(left, 16)
    if args:
        _write(left.local / _path(16), b"Retain my edit\n")
    before = _tip(left)
    original = Publisher._push
    winners = []

    def compete(publisher, tip, expected):
        assert expected == before and not winners
        target = 16 if kind == "same" else 17
        result = _completed(
            right.local, "describe", *describe_args(right, root / "rival", target)
        )
        assert result["publication"] == "verified"
        winners.append((_tip(right), result["operation_id"]))
        if kind == "policy":
            old = (right.code / ".aitm.toml").read_bytes()
            new = old.replace(b"uv run pytest", b"uv run ruff")
            assert new != old
            commit_file(right.code, ".aitm.toml", new)
            git(right.code, "push", "-q", "origin", f"HEAD:{DEFAULT}")
        return original(publisher, tip, expected)

    with chdir(left.local), patch.object(Publisher, "_push", compete):
        result = (
            stories.handle(("link",), ("16", "--blocked-by", "17"))
            if related
            else sync.handle(("sync",), args)
        )
    ((winner, winner_id),) = winners
    assert winner == _tip(right) != before
    assert (result.local, result.publication) == ("completed", "pending"), result
    cause = (
        "the committed policy changed before publication"
        if kind == "policy"
        else "read-set-changed"
    )
    assert f"Publication conflict: {cause}" in result.evidence, result
    assert result.recovery
    retained = git(left.local, "rev-parse", result.recovery)
    op = Publisher(left.policy.installation).request(result.operation_id)
    paths = [story_event_path(n) for n in (16, 17)]
    a_record, b_record = map(_record_path, (result.operation_id, winner_id))
    a = _read(left, retained, *paths, _path(16), a_record)
    b = _read(right, winner, *paths, a_record, b_record)
    assert (
        b[a_record] is None
        and loads(b[b_record])["command"]["operation_id"] == winner_id
    )
    assert loads(a[a_record])["request_digest"] == op.request_digest
    for n, path in enumerate(paths, 16):
        if n == (16 if kind == "same" else 17):
            assert b[path].startswith(_log(n))
            assert loads(b[path].splitlines()[-1])["operation_id"] == winner_id
        else:
            assert b[path] == _log(n)
        if related:
            assert op.intent.kind == "core.link"
            assert op.change.read_set == op.intent.related_preconditions
            pins = {entry.path: entry.digest for entry in op.change.read_set}
            assert pins[path] == sha256(_log(n)).hexdigest()
            assert a[path].startswith(_log(n))
            link = loads(a[path].splitlines()[-1])
            assert (link["type"], link["operation_id"]) == (
                "core.link.changed",
                result.operation_id,
            )
        else:
            assert a[path] == _log(n)
            assert a[_path(16)] == b"Retain my edit\n"
    if kind == "policy":
        current = preflight_policy(right.policy.installation).policy
        assert current and current.source.digest != op.policy_digest
    return retained


def _authored(root):
    left, right = _pair(root, {story_event_path(16): _log(16), _path(16): b"Base\n"})
    args = _bind(left, 16)
    rival = _bind(right, 16)
    path = _path(16)
    mine, theirs = b"My version\n", b"Their version\n"
    _write(left.local / path, mine)
    _write(right.local / path, theirs)
    assert _completed(right.local, "sync", *rival)["publication"] == "verified"
    winner = _tip(right)
    with chdir(left.local):
        result = sync.handle(("sync",), args)
    assert result.local == "conflict" and result.recovery, result
    assert "Authored bases changed. Preserved both bodies." in result.evidence
    copies = Path(result.recovery)
    assert (
        (copies / "local" / path).read_bytes()
        == (left.local / path).read_bytes()
        == mine
    )
    assert (
        (copies / "shared" / path).read_bytes()
        == _read(right, winner, path)[path]
        == theirs
    )
    assert _tip(left) == winner
    return result.recovery


def _ack(root, faults):
    left, right = _pair(root, {story_event_path(16): _log(16)})
    args = _bind(left, 16)
    path = _path(16)
    _write(left.local / path, b"Applied once\n")
    before = _tip(right)
    original = Publisher.publish

    def lose():
        raise OSError("C50 dropped ACK after push")

    def publish(publisher, operation):
        with faults.publication_ack(publisher, lose):
            return original(publisher, operation)

    with chdir(left.local), patch.object(Publisher, "publish", publish):
        pending = sync.handle(("sync",), args)
    assert (pending.local, pending.publication) == ("completed", "pending"), pending
    assert any("C50 dropped ACK after push" in detail for detail in pending.evidence)
    tip = _tip(right)
    assert git(_shared(right), "rev-list", "--count", f"{before}..{tip}") == "1"
    verified = _completed(left.local, "sync", *args)
    assert verified["operation_id"] == pending.operation_id
    assert verified["publication"] == "verified" and _tip(right) == tip
    observed = preflight_policy(right.policy.installation)
    assert observed.views.shared.valid_tip == tip
    record = _record_path(pending.operation_id)
    data = _read(right, tip, path, record)
    assert data[path] == b"Applied once\n"
    assert loads(data[record])["command"]["operation_id"] == pending.operation_id
    return pending.operation_id


def _allocation(root, faults):
    from aitm_core.graduation import GraduationService
    from tests.integration.test_c22 import create_draft, install_profile

    left, right = _pair(root, {".aitm/README.md": b"Shared allocation\n"})
    install_profile(left)
    mine = create_draft(left.policy.installation, "Left draft")
    theirs = create_draft(right.policy.installation, "Right draft")
    build = GraduationService.build
    proposals = []

    def compete(service, intent, issue, *args, **kwargs):
        proposals.append(issue.number)
        if len(proposals) == 1:
            winner = _completed(right.local, "graduate", "--draft", theirs.identity)
            assert (
                winner["issue"] == issue.number == 1
                and winner["publication"] == "verified"
            ), winner
        return build(service, intent, issue, *args, **kwargs)

    with chdir(left.local), faults.allocation(compete):
        result = stories.handle(("graduate",), ("--draft", mine.identity))
    assert (result.local, result.publication) == ("completed", "verified"), result
    assert proposals == [1, 2] and result.issue == 2
    tip = _tip(left)
    for number, source in ((1, theirs), (2, mine)):
        resumed = _completed(right.local, "graduate", "--draft", source.identity)
        assert resumed["issue"] == number
        path = story_event_path(number)
        row = loads(_read(right, tip, path)[path].splitlines()[0])
        assert row["data"]["source_id"] == source.identity
    assert _tip(right) == tip
    return tip


def _stale(root, faults):
    from aitm_core.machine import actions
    from aitm_core.models.evidence import ActionScope
    from aitm_core.services import ServicePorts

    seed = _log(16)
    key = "c50-projection"
    scope = ActionScope(
        origin_operation=key,
        owner="core",
        owner_version="1",
        action_id="core.backlog.project",
        target_version=1,
        attempt=None,
        workflow=loads(seed)["data"]["initial_state"],
    )
    event = dict(
        v=1,
        id=key,
        ts="2026-11-29T12:00:00Z",
        type="core.action.pending",
        story=16,
        actor={"kind": "tool"},
        operation_id=key,
        sequence=2,
        prior_log_digest=sha256(seed).hexdigest(),
        data=scope.model_dump(mode="json"),
    )
    pending = seed + dumps(event).encode() + b"\n"
    path = story_event_path(16)
    left, right = _pair(root, {path: pending, story_event_path(17): _log(17)})
    original = actions._no_op

    def advance(request):
        assert request.scope == scope
        result = _completed(
            right.local, "describe", *describe_args(right, root / "rival", 17)
        )
        assert result["publication"] == "verified"
        return original(request)

    adapter = actions.ActionAdapter("core", "1", scope.action_id, 1, "fenced", original)
    hooked = faults.stale_action(adapter, advance)
    runner = actions.ActionRunner(left.policy.installation, 16, ServicePorts())
    with patch.object(actions, "_no_op", hooked.reconcile):
        result = runner.retry_action(actions.ActionKey.retained(16, scope))
    assert result.local == "conflict", result
    assert (
        "Planning or policy advanced during replay. Retry the same action key."
        in result.evidence
    )
    for worker in (left, right):
        tip = worker.writer()
        assert _read(worker, tip, path)[path] == pending
    assert _tip(right) == right.writer()
    return key


def _repair(root, faults):
    from aitm_core.services import ServicePorts
    from aitm_core.store.repair import plan_repair, repair, repair_verifier

    left, right = _pair(root, {story_event_path(16): _log(16)})
    prefix = _tip(left)
    first = left.advance_planning(story_event_path(16), b"invalid\n")
    bad = left.advance_planning(".aitm/README.md", b"Invalid suffix\n")
    writer, reader = left.policy.installation, right.policy.installation
    for worker in (writer, reader):
        status = preflight_policy(worker).views.shared
        assert status.status == "quarantined" and status.checkpoint == bad, status
    plan = plan_repair(writer.store, bad, repository=writer.repository)
    assert plan.first_invalid == first and plan.valid_prefix.revision == prefix
    result = repair(writer, bad)
    assert result.command.publication == "verified", result
    ports = faults.repair(ServicePorts(), repair_verifier(reader.repository))
    verified = preflight_policy(reader, ports=ports).views.shared
    tip = _tip(right)
    assert verified.status == "verified" and verified.valid_tip == tip
    assert git(right.local, "rev-parse", f"{tip}^") == bad
    assert git(right.local, "diff", "--name-only", prefix, tip) == plan.receipt_path
    assert _read(right, tip, plan.receipt_path)[plan.receipt_path] == plan.receipt
    return tip


@dataclass
class DisposableRemotes:
    """Keep independent case evidence local to this test module's temporary root."""

    root: Path

    @cached_property
    def conflicts(self):
        return {
            **{
                kind: _compete(self.root / kind, kind)
                for kind in ("same", "related", "policy")
            },
            "authored": _authored(self.root / "authored"),
        }

    @cached_property
    def recovery(self):
        with SharedStoreFixture.create(self.root, self.root / "faults.json") as fixture:
            outcomes = {
                "publication_ack": _ack(self.root / "ack", fixture.faults),
                "allocation": _allocation(self.root / "allocation", fixture.faults),
                "stale_action": _stale(self.root / "stale", fixture.faults),
                "repair": _repair(self.root / "repair", fixture.faults),
            }
            assert set(fixture._journal.faults) == outcomes.keys()
            return outcomes


def run_shared_matrix(disposable_remotes: DisposableRemotes) -> QualificationReport:
    operations, bodies = _replay_disjoint_syncs(disposable_remotes.root / "writers")
    return QualificationReport(
        operations, bodies, disposable_remotes.conflicts, disposable_remotes.recovery
    )


@pytest.fixture(scope="module")
def remotes(tmp_path_factory):
    with pytest.MonkeyPatch.context() as environment:
        _isolated_git(environment)
        yield DisposableRemotes(tmp_path_factory.mktemp("c50"))


def test_disjoint_sync_replays_after_stale_lease(remotes):
    operations, bodies = _replay_disjoint_syncs(remotes.root / "writers")
    assert len(operations) == len(set(operations)) == 2
    assert bodies == {16: b"Left edit\n", 17: b"Right edit\n"}


def test_conflicting_inputs(remotes):
    assert set(remotes.conflicts) == {"same", "related", "policy", "authored"}
    assert all(remotes.conflicts.values())


def test_publication_recovery(remotes):
    assert set(remotes.recovery) == {
        "publication_ack",
        "allocation",
        "stale_action",
        "repair",
    }
    assert all(remotes.recovery.values())
