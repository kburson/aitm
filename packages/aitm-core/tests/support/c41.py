"""Seed code and planning observations for managed delivery recovery."""

import os
import sys
from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import datetime
from hashlib import sha256
from json import dumps, loads
from pathlib import Path
from subprocess import CompletedProcess

import pytest

from aitm_core.cli import deliver, evidence, lifecycle
from aitm_core.delivery.intent import DeliveryClaim, DeliveryIntent, TargetMutationGrant
from aitm_core.delivery.reconcile import read_claim
from aitm_core.delivery.record import _effective
from aitm_core.events import core_reducers, fold
from aitm_core.machine.guards import GuardDecision
from aitm_core.models.attempts import AttemptStarted, ClockChanged, SourceSnapshot
from aitm_core.models.binding import Binding, StoryRef
from aitm_core.models.common import CommandResult, LocalOutcome, RefObservation
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.operations import story_event_path
from aitm_core.relationships import EventContext
from aitm_core.reviews.activation import ReviewAuthority, _load
from aitm_core.rules.trips import _append
from aitm_core.services import ServicePorts, preflight_policy
from aitm_core.store import fetch
from aitm_core.store.continuity import ContinuityStatus, SharedFrontier
from aitm_core.store.fetch import Freshness, RefreshedViews
from aitm_core.store.workspace import Workspace
from tests.integration.test_c22 import OWNER, STAMP
from tests.integration.test_c28 import PROFILE
from tests.integration.test_c42 import (
    publish_fixture,
    seed_activated_review,
    seed_managed_run,
)
from tests.support.c07 import DEFAULT, PLANNING, WORKFLOW, installation
from tests.support.planning_repository import REMOTE, DiscardRepository
from tests.unit.test_c15 import graduated

STORY = 16
VERIFICATION = "refs/heads/verification"


class DeliveryRepository(DiscardRepository):
    """Answer literal Git requests and retain the observed effects of ref updates."""

    def __init__(self, directory, racer, *, profile=PROFILE):
        super().__init__(directory, {})
        self.racer = racer
        self.code = self._commit(
            self.code,
            {
                WORKFLOW: profile,
                ".aitm.toml": self.trees[self.code.tree][".aitm.toml"].replace(
                    b'githost = "none"', b'githost = "github"'
                ),
            },
            "Delivery policy",
        )
        self.base = self.code
        self.reviewed = self._commit(
            self.base, {"feature.md": b"reviewed bytes\n"}, "Reviewed changes"
        )
        self.later = self._commit(
            self.reviewed, {"later.md": b"later ordinary advancement\n"}, "Later change"
        )
        self.outbound[VERIFICATION] = self.reviewed.revision
        self.reflog = [(self.base.revision, "commit: Delivery policy")]
        self.target_checked_out = False
        self.target_updates = []
        self.recovery_refs = {}
        self.before_target_update = None
        self.failure = None

    @property
    def root(self):
        return self.directory

    def advance_ordinary(self):
        assert self.code == self.reviewed
        self.target_checked_out = True
        self.code = self.later
        self.reflog.insert(0, (self.code.revision, "commit: Later change"))

    def _worktree_bytes(self):
        primary = (
            b"worktree "
            + os.fsencode(self.root)
            + b"\0HEAD "
            + self.reviewed.revision.encode()
            + b"\0branch "
            + VERIFICATION.encode()
            + b"\0\0"
        )
        if self.target_checked_out:
            return (
                primary
                + b"worktree "
                + os.fsencode(self.racer)
                + b"\0HEAD "
                + self.code.revision.encode()
                + b"\0branch "
                + DEFAULT.encode()
                + b"\0\0"
            )
        return primary

    def _update_target(self, marker, ref, new, old):
        assert self.before_target_update is not None
        self.before_target_update(marker, ref, new, old)
        assert not self.target_checked_out
        assert not self.target_updates
        assert self.code.revision == old
        self.target_updates.append((ref, new, old))
        self.code = self.read_tree(new)
        self.reflog.insert(0, (new, marker))
        if self.failure == "lost-ack":
            raise OSError("target CAS acknowledgement lost")
        if self.failure is None:
            return
        assert self.failure == "interference"
        self.target_checked_out = True

    def _recover_checkout(self, data):
        start, old_option, previous, new_option, observed, prepare, commit = (
            data.decode("ascii").splitlines()
        )
        assert (start, old_option, new_option, prepare, commit) == (
            "start",
            "option no-deref",
            "option no-deref",
            "prepare",
            "commit",
        )
        create_old, old_ref, old = previous.split(" ")
        create_new, observed_ref, new = observed.split(" ")
        prefix, _, suffix = old_ref.rpartition("/")
        assert prefix.startswith("refs/aitm/recovery/checkout-") and suffix == "old"
        assert observed_ref == f"{prefix}/observed"
        assert (create_old, create_new, old, new) == (
            "create",
            "create",
            self.base.revision,
            self.reviewed.revision,
        )
        assert not self.recovery_refs
        self.recovery_refs.update({old_ref: old, observed_ref: new})
        self.outbound.update(self.recovery_refs)

    def _run(self, *args, data=None):
        def ok(stdout=b""):
            return CompletedProcess(args, 0, stdout, b"")

        match args:
            case ("check-ref-format", ref) if ref == VERIFICATION:
                return ok()
            case ("symbolic-ref", "-q", ref) if ref == VERIFICATION:
                return CompletedProcess(args, 1, b"", b"")
            case ("rev-parse", "--show-toplevel" | "--absolute-git-dir"):
                return ok(os.fsencode(self.root) + b"\n")
            case ("rev-parse", coordinate) if coordinate.endswith("^{tree}"):
                return ok(
                    (
                        self.read_tree(coordinate.removesuffix("^{tree}")).tree + "\n"
                    ).encode()
                )
            case ("check-ref-format", "refs/heads/competing-work"):
                return ok()
            case ("symbolic-ref", "-q", ref) if ref.startswith("refs/heads/"):
                return CompletedProcess(args, 1, b"", b"")
            case ("ls-tree", "-r", "--full-tree", "--name-only", "-z", tree):
                return ok(
                    b"".join(path.encode() + b"\0" for path in sorted(self.trees[tree]))
                )
            case ("worktree", "list", "--porcelain", "-z"):
                return ok(self._worktree_bytes())
            case ("merge-base", "--all", old, new):
                assert data is None and (old, new) == (
                    self.base.revision,
                    self.reviewed.revision,
                )
                return ok((self.base.revision + "\n").encode())
            case ("ls-remote", "--exit-code", "--refs", "--", remote, ref) if (
                remote,
                ref,
            ) == (REMOTE, PLANNING):
                return ok(f"{self.shared.revision}\t{self.ref}\n".encode())
            case ("reflog", "show", "--format=%H%x00%gs", ref) if ref == DEFAULT:
                return ok(
                    "".join(
                        f"{revision}\0{action}\n" for revision, action in self.reflog
                    ).encode()
                )
            case ("rev-list", "--first-parent", revision):
                assert revision == self.code.revision
                return ok(
                    "".join(f"{oid}\n" for oid in self._lineage(revision)).encode()
                )
            case (
                "update-ref",
                "--no-deref",
                "--create-reflog",
                "-m",
                marker,
                ref,
                new,
                old,
            ) if ref == DEFAULT:
                assert data is None
                self._update_target(marker, DEFAULT, new, old)
                return ok()
            case ("update-ref", "--stdin"):
                self._recover_checkout(data)
                return ok()
            case _:
                return super()._run(*args, data=data)


@dataclass
class DeliveryBoundary:
    repo: DeliveryRepository
    authority: ReviewAuthority
    intent: DeliveryIntent
    deliver: Callable[[], CommandResult]
    untouched: Path


def _seed_binding(repo, anchor, target, policy, *, profile=PROFILE):
    path = story_event_path(STORY)
    initial = loads(graduated())
    initial["data"]["initial_state"] = {
        "workflow_id": "project",
        "revision": sha256(profile).hexdigest(),
        "state_id": "dev",
        "label": "Implement",
    }
    initial["data"]["delivery_target"] = target.model_dump()
    raw = dumps(initial).encode() + b"\n"
    baseline = SourceSnapshot(commit=repo.base.revision, tree=repo.base.tree)
    binding = Binding(
        identity="fixture-c41-binding",
        generation=1,
        anchor=anchor.store,
        scope=StoryRef(story=STORY),
        purpose="implementation",
        session="writer",
        worktree=str(repo.root),
        git_directory=os.fsdecode(
            repo._git("rev-parse", "--absolute-git-dir").rstrip(b"\n")
        ),
        planning=SourceSnapshot(commit=repo.tip().revision, tree=repo.tip().tree),
        paths=(),
        attempt="fixture-attempt",
        branch=VERIFICATION,
        source=baseline,
    )
    context = EventContext("fixture-c41", OWNER, STAMP, policy.source.digest)
    opened = AttemptStarted(
        attempt=binding.attempt,
        generation=binding.generation,
        plan_generation=1,
        source=baseline,
        binding=binding.identity,
        allowance_millis=3000,
    )
    clock = ClockChanged(
        attempt=binding.attempt,
        generation=binding.generation,
        cause_event_id="fixture-c41:open:16",
        **{"from": None, "to": "active"},
        observed_at=datetime.fromisoformat(STAMP),
        used_millis=0,
    )
    events = _append(
        context,
        fold(raw.splitlines(keepends=True), core_reducers()),
        raw,
        [
            ("core.attempt.started", opened, "open"),
            ("core.attempt.clock.changed", clock, "clock"),
        ],
        include_null_data=True,
    )
    publish_fixture(
        repo,
        repo.tip(),
        {path: raw + b"\n".join(events.records) + b"\n"},
        "fixture-init",
    )
    repo.shared = repo.tip()
    Workspace(anchor).persist(binding)
    return binding


@pytest.fixture(name="delivery")
def delivery_boundary(tmp_path, monkeypatch):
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
            raise AssertionError(f"Unexpected process launch during C41: {event}")

    sys.addaudithook(guard)

    def setup(failure=None, *, profile=PROFILE, seed_attempt=None, findings=()):
        root = tmp_path / "code"
        racer = tmp_path / "racer"
        root.mkdir()
        racer.mkdir()
        untouched = racer / "untracked.txt"
        untouched.write_bytes(b"preserve this\n")
        repo = DeliveryRepository(root, racer, profile=profile)
        repo.failure = failure
        anchor = installation(repo, repo.genesis.revision)
        anchor = replace(
            anchor, store=anchor.store.model_copy(update={"planning_remote": REMOTE})
        )

        def refresh(request):
            assert request.installation.repository is repo
            _, current = repo.observe_shared()
            shared = RefObservation(
                ref=PLANNING, remote=REMOTE, observed_commit=repo.shared.revision
            )
            return RefreshedViews(
                local=RefObservation(ref=DEFAULT, observed_commit=repo.code.revision),
                planning=RefObservation(ref=PLANNING, observed_commit=current.revision),
                shared=SharedFrontier(
                    ContinuityStatus.VERIFIED,
                    repo.genesis.revision,
                    repo.shared.revision,
                    shared,
                    False,
                ),
                code_freshness=Freshness.FRESH,
            )

        def select_repo(path, ref):
            assert path == root
            assert ref in (
                "refs/heads/aitm-delivery-probe",
                "refs/heads/aitm-lifecycle-probe",
                "refs/heads/aitm-closeout-probe",
            )
            return repo

        def active_installation(selected):
            assert selected is repo
            return anchor, repo.base.revision

        monkeypatch.setattr(fetch, "refresh_refs", refresh)
        monkeypatch.setattr(fetch, "cached_refs", refresh)
        for cli in (lifecycle, deliver, evidence):
            monkeypatch.setattr(cli, "Repository", select_repo)
            monkeypatch.setattr(cli, "_active_installation", active_installation)
        monkeypatch.chdir(root)
        policy = preflight_policy(anchor).policy
        assert policy is not None and policy.revision == repo.base.revision
        target = DeliveryTarget(repository=anchor.code_repository, ref=DEFAULT)
        binding = _seed_binding(repo, anchor, target, policy, profile=profile)
        if seed_attempt is not None:
            seed_attempt(repo, binding, policy)
            repo.shared = repo.tip()
        source = SourceSnapshot(commit=repo.reviewed.revision, tree=repo.reviewed.tree)

        def source_observation(installation, selected, selected_policy):
            assert installation is anchor
            assert selected.identity == binding.identity
            assert selected_policy.revision == repo.code.revision
            return source

        def verify_binding_worktree(workspace, selected):
            assert workspace.repo is repo and selected.identity == binding.identity
            assert workspace._coordinates() == (
                selected.worktree,
                selected.git_directory,
            )

        monkeypatch.setattr(lifecycle, "_source", source_observation)
        monkeypatch.setattr(
            Workspace, "verify_binding_worktree", verify_binding_worktree
        )
        manifest, execution = seed_managed_run(repo, binding, source, policy)
        repo.shared = repo.tip()

        def fixture_guard(call):
            assert call.identifier == "core.dev.review-candidate-current"
            return GuardDecision("pass", "explicit-fixture-c76")

        coordinates = (
            "--binding",
            binding.identity,
            "--generation",
            str(binding.generation),
            "--session",
            binding.session,
        )
        entered = lifecycle.handle(
            ("promote",),
            (str(STORY), *coordinates),
            ports=ServicePorts(story_exit_guards=fixture_guard),
        )
        assert entered.local == LocalOutcome.COMPLETED, entered
        seed_activated_review(
            repo,
            binding,
            policy,
            manifest,
            execution,
            target,
            repo.base.revision,
            findings=findings,
        )
        repo.shared = repo.tip()

        def grant(proposed):
            return TargetMutationGrant(
                intent=proposed.digest,
                authorization="fixture-owner",
                proof_refs=("fixture-grant",),
            )

        authority = ReviewAuthority(
            Workspace(anchor),
            STORY,
            binding.identity,
            binding.generation,
            binding.session,
            ServicePorts(delivery_mutation_authority=grant),
        )
        intent = DeliveryIntent(
            review=_effective(_load(authority), "pass"),
            target=target,
            method="fast-forward",
            previous_target=repo.base.revision,
            merge_base=repo.base.revision,
            result=source,
        )
        intent_file = tmp_path / "managed-intent.json"
        intent_file.write_bytes(intent.content)

        def assert_claim_before_cas(marker, ref, new, old):
            assert (marker, ref, new, old) == (
                f"aitm-managed-delivery:{intent.digest}",
                target.ref,
                source.commit,
                repo.base.revision,
            )
            view = _load(authority)
            assert view.snapshot == repo.shared == repo.tip()
            raw = repo.read_blobs(repo.shared.tree, (intent.manifest_path,))[
                intent.manifest_path
            ]
            claim = DeliveryClaim(
                intent=intent,
                grant=grant(intent),
                binding=binding.identity,
                code_revision=repo.base.revision,
            )
            assert raw == claim.content
            assert read_claim(view, intent) == claim

        repo.before_target_update = assert_claim_before_cas

        def run_delivery():
            return deliver.handle(
                ("deliver",),
                (
                    "--story",
                    str(STORY),
                    *coordinates,
                    "--managed-intent",
                    str(intent_file),
                ),
                ports=authority.ports,
            )

        return DeliveryBoundary(repo, authority, intent, run_delivery, untouched)

    yield setup
    active = False
