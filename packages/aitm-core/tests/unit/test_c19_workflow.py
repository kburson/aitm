"""Exercise C19 discard and publication against pinned, in-memory Git objects."""

from copy import copy
from dataclasses import replace
from datetime import datetime
from hashlib import sha256
from json import dumps
from pathlib import PurePosixPath
from subprocess import CompletedProcess

import pytest

from aitm_core.cli import drafts as cli
from aitm_core.drafts import Intake, Tombstone
from aitm_core.models.binding import EntityRef
from aitm_core.models.common import LocalOutcome, RefObservation
from aitm_core.models.events import EventActor
from aitm_core.models.operations import OperationOwner
from aitm_core.services import preflight_policy
from aitm_core.store import fetch
from aitm_core.store.backend import Snapshot
from aitm_core.store.continuity import ContinuityStatus, SharedFrontier
from aitm_core.store.fetch import Freshness, RefreshedViews
from aitm_core.store.git_backend import _record_path
from aitm_core.store.objects import GitCommandError, UnknownTree
from aitm_core.store.publication import Publisher
from tests.support.c07 import (
    DEFAULT,
    PLANNING,
    WORKFLOW,
    WORKFLOW_BYTES,
    installation,
    settings_at,
)
from tests.unit.test_c19_intake import STAMP

REMOTE = "fixture"
DESTINATION = "memory:fixture"
DISCARDED = ".aitm/drafts/discarded/"
README = ".aitm/README.md"
OWNER = OperationOwner(actor=EventActor(kind="tool", harness="test"))


def oid(raw):
    return sha256(raw).hexdigest()[:40]


class DiscardRepository:
    """Model storage and ref observations without making publication decisions."""

    ref = PLANNING
    oid_length = 40

    def __init__(self, directory, files):
        self.directory = directory
        self.commits = {}
        self.trees = {}
        self.parents = {}
        self.subjects = {}
        self.objects = {}
        self.outbound = {}
        self.lease_attempts = []
        self.cas_attempts = []
        self.shared_contender = None
        self.local_contender = None
        self.genesis = self._commit(None, {}, "aitm-planning-root: v1")
        settings = settings_at(self.genesis.revision).replace(
            'branch = "records"', f'branch = "records"\nremote = "{REMOTE}"'
        )
        self.code = self._commit(
            None, {".aitm.toml": settings.encode(), WORKFLOW: WORKFLOW_BYTES}, "Policy"
        )
        self.current = self.shared = self._commit(self.genesis, files, "Seed drafts")

    def _commit(self, base, writes, subject):
        files = dict(self.trees[base.tree]) if base is not None else {}
        for path, raw in writes.items():
            if raw is None:
                del files[path]
            else:
                files[path] = raw
        tree = self._tree(files)
        parent = base.revision if base is not None else None
        revision = oid(dumps([parent, tree, subject]).encode())
        commit = Snapshot("c19-fixture", revision, tree)
        self.commits[revision] = commit
        self.parents[revision] = parent
        self.subjects[revision] = subject
        return commit

    def _tree(self, files):
        tree = oid(
            dumps(sorted((path, raw.hex()) for path, raw in files.items())).encode()
        )
        self.trees[tree] = files
        return tree

    def _oid(self, revision):
        assert len(revision) == self.oid_length and int(revision, 16) >= 0
        return revision

    def cold_reader(self, directory):
        reader = copy(self)
        reader.directory = directory
        reader.current = self.shared
        reader.outbound = {}
        reader.lease_attempts = []
        reader.cas_attempts = []
        return reader

    def tip(self):
        return self.current

    def read_tree(self, revision):
        try:
            return self.commits[revision]
        except KeyError as error:
            raise UnknownTree(revision) from error

    def read_blobs(self, tree, paths):
        return {path: self.trees[tree].get(path) for path in paths}

    def parent(self, snapshot):
        return self.parents[snapshot.revision]

    def _lineage(self, revision):
        while revision is not None:
            yield revision
            revision = self.parents[revision]

    def record_origin(self, snapshot, path):
        raw = self.trees[snapshot.tree][path]
        origin = snapshot
        for revision in self._lineage(self.parent(snapshot)):
            candidate = self.read_tree(revision)
            if self.trees[candidate.tree].get(path) != raw:
                break
            origin = candidate
        return origin

    def create_commit(self, base, writes, operation_id):
        return self._commit(base, writes, f"AITM operation {operation_id}")

    def compare_and_swap(self, replacement, expected):
        self.cas_attempts.append((replacement, expected))
        if self.local_contender is not None:
            self.current = self.local_contender
            self.local_contender = None
        if self.current.revision != expected:
            return False
        self.current = self.read_tree(replacement)
        return True

    def competing_commit(self, writes):
        return self._commit(self.current, writes, "Competing writer")

    def _ref(self, name):
        if name == self.ref:
            return self.current.revision
        if name == DEFAULT:
            return self.code.revision
        return self.outbound.get(name)

    def _entry(self, path, raw):
        return f"100644 blob {oid(raw)}\t{path}\0".encode()

    def _git(self, *args, data=None):
        result = self._run(*args, data=data)
        if result.returncode:
            raise GitCommandError(args[0], result.stderr)
        return result.stdout

    def _run(self, *args, data=None):
        def ok(stdout=b""):
            return CompletedProcess(args, 0, stdout, b"")

        def absent():
            return CompletedProcess(args, 1, b"", b"fixture ref or object not found")

        match args:
            case ("check-ref-format", ref) if ref in (
                DEFAULT,
                self.ref,
                "refs/remotes/fixture/HEAD",
            ):
                return ok()
            case ("rev-parse", "--path-format=absolute", "--git-common-dir"):
                return ok(str(self.directory).encode() + b"\n")
            case ("rev-parse", "--is-shallow-repository"):
                return ok(b"false\n")
            case ("worktree", "list", "--porcelain", "-z"):
                return ok()
            case ("symbolic-ref", "-q", ref) if ref in (DEFAULT, self.ref):
                return absent()
            case ("rev-parse", "--verify", coordinate) if (
                coordinate == f"{DEFAULT}^{{commit}}"
            ):
                return ok(self.code.revision.encode() + b"\n")
            case (
                ("show-ref", "--verify", "--hash", ref)
                | ("show-ref", "--hash", "--verify", ref)
                | ("rev-parse", "--quiet", "--verify", ref)
            ):
                value = self._ref(ref)
                return ok(value.encode() + b"\n") if value is not None else absent()
            case ("rev-parse", coordinate) if ":" in coordinate:
                tree, folder = coordinate.split(":", 1)
                prefix = folder + "/"
                files = {
                    path.removeprefix(prefix): raw
                    for path, raw in self.trees[tree].items()
                    if path.startswith(prefix)
                }
                assert files, coordinate
                return ok(self._tree(files).encode() + b"\n")
            case ("merge-base", "--is-ancestor", older, newer):
                return ok() if older in self._lineage(newer) else absent()
            case ("merge-base", left, right):
                other = set(self._lineage(right))
                common = next(
                    (rev for rev in self._lineage(left) if rev in other), None
                )
                return ok(common.encode() + b"\n") if common is not None else absent()
            case ("rev-list", "--reverse", "--topo-order", "--parents", revision):
                rows = (
                    " ".join(filter(None, (rev, self.parents[rev])))
                    for rev in reversed(tuple(self._lineage(revision)))
                )
                return ok("".join(f"{row}\n" for row in rows).encode())
            case ("rev-list", "--first-parent", "--reverse", span):
                excluded, latest = span.split("..", 1)
                older = set(self._lineage(excluded))
                revisions = [rev for rev in self._lineage(latest) if rev not in older]
                return ok("".join(f"{rev}\n" for rev in reversed(revisions)).encode())
            case ("cat-file", "commit", revision):
                commit = self.read_tree(revision)
                parent = self.parent(commit)
                header = f"tree {commit.tree}\n"
                if parent is not None:
                    header += f"parent {parent}\n"
                return ok(f"{header}\n{self.subjects[revision]}\n".encode())
            case ("cat-file", "-t", revision):
                if revision in self.commits:
                    return ok(b"commit\n")
                return ok(b"tree\n") if revision in self.trees else absent()
            case ("cat-file", "blob", ref):
                value = self.outbound.get(ref)
                return ok(self.objects[value]) if value is not None else absent()
            case ("show", "-s", fmt, revision) if fmt in ("--format=%s", "--format=%B"):
                return ok(self.subjects[revision].encode() + b"\n")
            case ("ls-tree", "-r", "-z", "--full-tree", tree):
                return ok(
                    b"".join(
                        self._entry(path, raw)
                        for path, raw in sorted(self.trees[tree].items())
                    )
                )
            case ("--literal-pathspecs", "ls-tree", "-z", tree, "--", path):
                raw = self.trees[tree].get(path)
                return ok(self._entry(path, raw) if raw is not None else b"")
            case ("hash-object", "-w", "--stdin"):
                key = oid(data)
                self.objects[key] = data
                return ok(key.encode() + b"\n")
            case ("update-ref", "--no-deref", ref, replacement, expected):
                assert ref.startswith("refs/aitm/")
                if self.outbound.get(ref, "0" * self.oid_length) != expected:
                    return absent()
                self.outbound[ref] = replacement
                return ok()
            case ("remote", "get-url", "--", remote) if remote == REMOTE:
                return ok(DESTINATION.encode() + b"\n")
            case ("push", "--porcelain", lease, "--", endpoint, update):
                prefix = f"--force-with-lease={self.ref}:"
                assert lease.startswith(prefix) and endpoint == DESTINATION
                revision, ref = update.split(":", 1)
                assert ref == self.ref
                expected = lease.removeprefix(prefix)
                self.lease_attempts.append((revision, expected))
                if self.shared_contender is not None:
                    self.shared = self.shared_contender
                    self.shared_contender = None
                if self.shared.revision != expected:
                    return absent()
                self.shared = self.read_tree(revision)
                return ok()
            case _:
                raise AssertionError(f"Unexpected Git adapter request: {args!r}")


def draft(slug, identity, suffix=""):
    ref = EntityRef(
        identity=identity,
        document=f".aitm/drafts/2026-11/20261127-1455-{slug}{suffix}/draft.md",
    )
    metadata = {
        "schema": "aitm.intake/v1",
        "event": "core.draft.created",
        "identity": identity,
        "title": slug,
        "slug": slug,
        "created": STAMP.isoformat(),
        "tags": [],
    }
    return ref, f"---\n{dumps(metadata)}\n---\nDraft body\n".encode()


def tombstones(repository, snapshot):
    return {
        path: Tombstone.model_validate_json(raw)
        for path, raw in repository.trees[snapshot.tree].items()
        if path.startswith(DISCARDED)
    }


def attach(ref, name):
    return str(PurePosixPath(ref.document).parent / "attachments" / name)


def draft_tree(repository, snapshot, ref):
    return (
        repository._git(
            "rev-parse", f"{snapshot.tree}:{PurePosixPath(ref.document).parent}"
        )
        .strip()
        .decode()
    )


@pytest.fixture
def discard_boundary(tmp_path, monkeypatch):
    def install(repository):
        anchor = installation(repository, repository.genesis.revision)
        return replace(
            anchor, store=anchor.store.model_copy(update={"planning_remote": REMOTE})
        )

    def refresh(request):
        repo = request.installation.repository
        shared = RefObservation(
            ref=PLANNING, remote=REMOTE, observed_commit=repo.shared.revision
        )
        return RefreshedViews(
            local=RefObservation(ref=DEFAULT, observed_commit=repo.code.revision),
            planning=RefObservation(ref=PLANNING, observed_commit=repo.tip().revision),
            shared=SharedFrontier(
                ContinuityStatus.VERIFIED,
                repo.genesis.revision,
                repo.shared.revision,
                shared,
                False,
            ),
            code_freshness=Freshness.FRESH,
        )

    class FixtureClock(datetime):
        @classmethod
        def now(cls, tz=None):
            return STAMP.astimezone(tz)

    monkeypatch.setattr(fetch, "refresh_refs", refresh)
    monkeypatch.setattr(cli, "datetime", FixtureClock)

    def make(files):
        repository = DiscardRepository(tmp_path / "writer", files)

        def session(repo=repository):
            anchor = install(repo)
            prepared = preflight_policy(anchor)
            assert (
                prepared.outcome == LocalOutcome.COMPLETED
                and prepared.policy is not None
            )
            assert prepared.policy.routing == prepared.policy.proposed_routing
            return Intake(
                anchor, repo.tip(), prepared.policy.source.digest, OWNER, STAMP
            )

        def cli_discard(repo, ref, reason):
            anchor = install(repo)
            path = tmp_path / "anchor.json"
            path.write_text(anchor.store.model_dump_json())

            def select_repository(root, target):
                assert root == tmp_path and target == PLANNING
                return repo

            def load_repository(selected, store, descriptor):
                assert selected is repo and store == anchor.store and descriptor is None
                return anchor

            monkeypatch.setattr(cli, "Repository", select_repository)
            monkeypatch.setattr(cli, "load_installation", load_repository)
            return cli.handle(
                ("draft", "discard"),
                (
                    ref.identity,
                    "--reason",
                    reason,
                    "--anchor",
                    str(path),
                    "--repository",
                    str(tmp_path),
                ),
            )

        return repository, session, cli_discard

    return make


def test_discard_is_atomic_and_retries_without_outbound_state(discard_boundary):
    ref, raw = draft("atomic-discard", "seeded-draft")
    attachment = attach(ref, "notes.md")
    notes = b"Supporting notes\n"
    repo, _, discard = discard_boundary({ref.document: raw, attachment: notes})
    before = repo.tip()
    folder = draft_tree(repo, before, ref)

    command = discard(repo, ref, "Superseded")

    assert (command.local, command.publication) == ("completed", "verified")
    after = repo.tip()
    assert repo.parent(after) == before.revision and repo.shared == after
    assert repo.read_blobs(before.tree, (attachment,)) == {attachment: notes}
    assert repo.read_blobs(after.tree, (ref.document, attachment)) == {
        ref.document: None,
        attachment: None,
    }
    [(path, saved)] = tombstones(repo, after).items()
    assert path == f"{DISCARDED}20261127-1455-atomic-discard.json"
    assert saved.entity == ref and saved.operation_id == command.operation_id
    assert saved.prior_tree == before.tree and saved.draft_tree == folder
    assert saved.attachments == {attachment: sha256(notes).hexdigest()}
    assert repo._git("cat-file", "-t", folder).strip() == b"tree"
    assert repo.read_blobs(folder, ("draft.md", "attachments/notes.md")) == {
        "draft.md": raw,
        "attachments/notes.md": notes,
    }
    cold = repo.cold_reader(repo.directory.with_name("cold-reader"))
    commit_count = len(repo.commits)
    retry = discard(cold, ref, "Superseded")

    assert (retry.local, retry.publication, retry.operation_id) == (
        "completed",
        "verified",
        command.operation_id,
    )
    assert cold.tip() == cold.shared == repo.tip() == repo.shared == after
    assert len(repo.commits) == commit_count
    assert cold.outbound == {} and cold.lease_attempts == []


def test_same_name_tombstone_collision_retains_both_discards(discard_boundary):
    left, left_raw = draft("concurrent-tombstone", "left")
    right, right_raw = draft("concurrent-tombstone", "right", "-2")
    repo, session, _ = discard_boundary(
        {left.document: left_raw, right.document: right_raw}
    )
    before = repo.tip()
    first = f"{DISCARDED}20261127-1455-concurrent-tombstone.json"
    second = f"{DISCARDED}20261127-1455-concurrent-tombstone-2.json"
    winner = Tombstone(
        entity=right,
        title="concurrent-tombstone",
        reason="Competing discard",
        discarded_by=OWNER.actor,
        discarded_at=STAMP,
        operation_id="fixture-competing-discard",
        prior_tree=before.tree,
        draft_tree=draft_tree(repo, before, right),
        attachments={},
    )
    competing = repo.competing_commit(
        {right.document: None, first: winner.model_dump_json().encode()}
    )
    repo.shared_contender = competing

    pending = session().discard_draft(left.identity, "Competing discard")

    assert (pending.command.local, pending.command.publication) == (
        "completed",
        "pending",
    )
    assert pending.command.recovery and repo.shared == competing
    assert repo.outbound[pending.command.recovery] == pending.snapshot.revision

    resolved = session().discard_draft(left.identity, "Competing discard")

    assert (resolved.command.local, resolved.command.publication) == (
        "completed",
        "verified",
    )
    assert resolved.command.operation_id != pending.command.operation_id
    assert repo.outbound[pending.command.recovery] == pending.snapshot.revision
    assert (competing.revision, pending.snapshot.revision) in repo.cas_attempts
    assert repo.parent(repo.shared) == competing.revision
    assert {
        path: saved.entity for path, saved in tombstones(repo, repo.shared).items()
    } == {
        first: right,
        second: left,
    }


def test_lost_local_cas_keeps_request_without_receipt(discard_boundary):
    ref, raw = draft("lost-cas", "draft-before-cas")
    repo, session, _ = discard_boundary({ref.document: raw})
    intake = session()
    competitor = repo.competing_commit({README: b"Concurrent change\n"})
    repo.local_contender = competitor

    failed = intake.discard_draft(ref.identity, "Replaced")

    ((discard_revision, expected),) = repo.cas_attempts
    assert expected == intake.snapshot.revision
    assert repo._git("show", "-s", "--format=%s", discard_revision).startswith(
        b"AITM operation draft-discard-"
    )
    assert failed.command.local == "conflict" and repo.tip() == competitor
    request = Publisher(intake.installation).request(failed.command.operation_id)
    assert request.intent.kind == "core.draft.discarded"
    record = _record_path(failed.command.operation_id)
    assert repo.read_blobs(competitor.tree, (record,)) == {record: None}
    assert tombstones(repo, competitor) == {}

    retried = session().discard_draft(ref.identity, "Replaced")

    assert (retried.command.local, retried.command.publication) == (
        "completed",
        "verified",
    )
    assert retried.command.operation_id != failed.command.operation_id
    assert repo.shared == retried.snapshot
    assert repo.parent(repo.shared) == competitor.revision
    assert repo.read_blobs(repo.shared.tree, (README,)) == {
        README: b"Concurrent change\n"
    }


@pytest.mark.parametrize(
    "change_attachment", [False, True], ids=["disjoint", "attachment"]
)
def test_publication_replays_only_disjoint_changes(discard_boundary, change_attachment):
    ref, raw = draft("git-race", "racing-draft")
    repo, session, _ = discard_boundary({ref.document: raw})
    before = repo.tip()
    initial_folder = draft_tree(repo, before, ref)
    path = attach(ref, "new.md") if change_attachment else README
    payload = b"Concurrent planning write"
    previous_tombstones = tombstones(repo, repo.shared)
    competing = repo.competing_commit({path: payload})
    repo.shared_contender = competing

    result = session().discard_draft(ref.identity, "Race")

    assert result.command.local == "completed"
    assert repo.lease_attempts[0] == (result.snapshot.revision, before.revision)
    assert repo.read_blobs(repo.shared.tree, (path,)) == {path: payload}
    if change_attachment:
        assert result.command.publication == "pending" and result.command.recovery
        assert repo.outbound[result.command.recovery] == result.snapshot.revision
        assert repo.shared == competing
        assert (
            b"Draft body"
            in repo.read_blobs(repo.shared.tree, (ref.document,))[ref.document]
        )
        assert tombstones(repo, repo.shared) == previous_tombstones
        assert len(repo.lease_attempts) == 1
    else:
        assert result.command.publication == "verified"
        assert repo.parent(repo.shared) == competing.revision
        assert repo.lease_attempts[1:] == [(repo.shared.revision, competing.revision)]
        saved = tombstones(repo, repo.shared)[f"{DISCARDED}20261127-1455-git-race.json"]
        assert saved.entity == ref and saved.draft_tree == initial_folder
        assert repo._git("cat-file", "-t", saved.draft_tree).strip() == b"tree"


def test_discard_refuses_invalid_planning_history(discard_boundary):
    ref, raw = draft("invalid-history", "untrusted-parent")
    repo, session, _ = discard_boundary({ref.document: raw})
    repo.current = invalid = repo.competing_commit({"outside-planning.md": b"Invalid"})
    result = session().discard_draft(ref.identity, "Reject untrusted history")

    assert result.command.local == "integrity-error"
    assert "outside planning data paths" in result.reason
    assert repo.tip() == invalid and repo.lease_attempts == []
