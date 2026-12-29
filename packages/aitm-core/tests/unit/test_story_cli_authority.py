"""Exercise installed story routes with fake allocation and storage authorities."""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from aitm_core.cli import stories
from aitm_core.graduation import GraduationConflict, ordinary_finalization
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.models.config import BacklogIssuer, DeliveryTarget
from aitm_core.models.identity import FrozenFinalization
from aitm_core.providers.backlog import (
    GraduationIntent,
    GraduationResult,
    IdentityReservation,
    IssueRef,
)
from aitm_core.providers.identity import ReservationRecord
from aitm_core.relationships import LinkRequest

GRADUATE = ("graduate",)
RESUME = ("graduate", "resume")
DEFAULT = "refs/heads/trunk"
TARGET = DeliveryTarget(repository="example/work", ref=DEFAULT)


@pytest.fixture
def story_routes(monkeypatch):
    issuer = BacklogIssuer(
        backlog="local",
        backlog_repository="example/work",
        numbering_namespace="fixture",
    )
    intent = GraduationIntent(
        operation_id="retained",
        source_kind="draft",
        source_id="draft",
        source_digest="a" * 64,
        issuer=issuer,
        shared=False,
        delivery_target=TARGET,
    )
    finished = CommandResult(
        operation_id=intent.operation_id, local=LocalOutcome.COMPLETED
    )
    accepted = GraduationResult(
        intent=intent,
        command=finished,
        issue=IssueRef(issuer=issuer, number=16),
    )
    allocator = Mock()
    allocator.resume.return_value = accepted
    allocator.graduate.return_value = accepted
    service = Mock()
    service.prepare_draft.return_value = intent
    service.link.return_value = SimpleNamespace(command=finished)
    service.snapshot.return_value = SimpleNamespace(tree="pinned")
    service.installation = SimpleNamespace(
        issuer=issuer,
        code_repository=TARGET.repository,
        code_remote_ref=None,
        store=SimpleNamespace(code_default_ref=DEFAULT),
        repository=Mock(),
    )
    monkeypatch.setattr(stories, "Repository", Mock())
    monkeypatch.setattr(
        stories, "_active_installation", Mock(return_value=(service.installation, None))
    )
    monkeypatch.setattr(stories, "GraduationService", Mock(return_value=service))
    monkeypatch.setattr(stories, "LocalBacklog", Mock(return_value=allocator))
    return service, allocator, accepted


@pytest.mark.parametrize(
    "args, expected",
    [
        (("16", "--parent", "18"), LinkRequest(story=16, other=18, relation="parent")),
        (
            ("16", "--blocked-by", "18", "--remove"),
            LinkRequest(story=16, other=18, relation="blocked-by", remove=True),
        ),
    ],
)
def test_story_link_routes_preserve_target_and_remove_intent(
    story_routes, args, expected
):
    service, _, accepted = story_routes
    assert stories.handle(("link",), args) == accepted.command
    service.link.assert_called_once_with(expected)


def test_local_graduation_resumes_only_the_same_scope(story_routes):
    service, allocator, _ = story_routes
    assert stories.handle(RESUME, ("retained",)).issue == 16
    assert stories.handle(GRADUATE, ("--draft", "draft")).issue == 16
    answer = stories.handle(GRADUATE, ("--draft", "draft", "--kind", "epic"))
    assert answer.local == LocalOutcome.CONFLICT
    assert "scope differs" in answer.evidence[0]
    service.prepare_draft.assert_not_called()
    allocator.resume.return_value = None
    assert stories.handle(RESUME, ("missing",)).local == LocalOutcome.CONFLICT
    assert stories.handle(GRADUATE, ("--draft", "draft")).issue == 16
    assert service.prepare_draft.call_args.args[2] == TARGET


def test_story_routes_refuse_missing_external_authority_and_classify_errors(
    story_routes,
):
    service, _, _ = story_routes
    service.installation.issuer = SimpleNamespace(backlog="external")
    assert stories.handle(RESUME, ("retained",)).local == LocalOutcome.UNAVAILABLE
    assert (
        stories.handle(GRADUATE, ("--draft", "draft")).local == LocalOutcome.UNAVAILABLE
    )
    assert (
        stories.handle(("link",), ("wrong", "--parent", "18")).local
        == LocalOutcome.INTEGRITY_ERROR
    )
    service.link.side_effect = OSError("service unavailable")
    answer = stories.handle(("link",), ("16", "--parent", "18"))
    assert answer.local == LocalOutcome.UNAVAILABLE
    assert answer.evidence == ("service unavailable",)


def test_story_external_reservation_and_resume_use_verified_readback(
    story_routes, monkeypatch
):
    service, _, accepted = story_routes
    provider = Mock()
    authority = Mock()
    bind = Mock(return_value=authority)
    monkeypatch.setattr(stories, "IdentityAuthority", bind)
    finalized = accepted.intent.model_copy(
        update={
            "finalization": FrozenFinalization.from_intent(ordinary_finalization())
        },
    )
    reservation = IdentityReservation(key="retained-key", intent=finalized)
    authority.reserve_identity.return_value = reservation
    service.finalize_external_identity.return_value = SimpleNamespace(
        command=accepted.command
    )
    readback = Mock(return_value=SimpleNamespace(issue=accepted.issue))
    monkeypatch.setattr(stories, "completed_record", readback)
    assert (
        stories.handle(GRADUATE, ("--draft", "draft"), identity_provider=provider).issue
        == 16
    )
    authority.reserve_identity.assert_called_once_with(accepted.intent)
    service.finalize_external_identity.assert_called_with(
        authority, reservation, ordinary_finalization()
    )
    path = ".aitm/identity/fixture/reservation.json"
    monkeypatch.setattr(stories, "_entries", Mock(return_value=(path, "ignore.txt")))
    service.installation.repository.read_blobs.return_value = {
        path: ReservationRecord(reservation=reservation).model_dump_json().encode(),
    }
    assert (
        stories.handle(RESUME, ("retained-key",), identity_provider=provider).issue
        == 16
    )
    service.installation.repository.read_blobs.assert_called_with("pinned", (path,))
    unknown = stories.handle(RESUME, ("unknown",), identity_provider=provider)
    assert unknown.local == LocalOutcome.CONFLICT
    readback.return_value = None
    with pytest.raises(GraduationConflict, match="no verified identity"):
        stories._external(service, authority, reservation)


def test_shared_graduation_keeps_issue_hidden_until_confirmed(
    story_routes, monkeypatch
):
    service, _, accepted = story_routes
    pending = accepted.command.model_copy(
        update={"publication": PublicationOutcome.PENDING}
    )
    service.finalize_external_identity.return_value = SimpleNamespace(command=pending)
    reservation = IdentityReservation(
        key="retained-key",
        intent=accepted.intent.model_copy(update={"shared": True}),
    )
    readback = Mock()
    monkeypatch.setattr(stories, "completed_record", readback)
    answer = stories._external(service, Mock(), reservation)
    assert answer.issue is None
    assert answer.publication == PublicationOutcome.PENDING
    readback.assert_not_called()


def test_defect_report_cli_requires_one_unambiguous_report(story_routes):
    service, _, accepted = story_routes
    raw = (
        '{"affected":18,"revision":"0123456789abcdef0123456789abcdef01234567",'
        '"expected":"saved","observed":"lost","reproduction":"reload","investigations":[20]}'
    )
    args = ("16", "--defect-evidence", raw)
    for invalid in (
        args + ("--remove",),
        args + args[1:],
        args + ("--parent", "22"),
        (*args[:2], '{"affected":17,' + raw[1:]),
    ):
        assert stories.handle(("link",), invalid).local == LocalOutcome.INTEGRITY_ERROR
    service.link.assert_not_called()
    assert stories.handle(("link",), args) == accepted.command
    request = service.link.call_args.args[0]
    assert (request.story, request.other, request.relation) == (
        16,
        18,
        "defect-evidence",
    )
    assert request.evidence.investigations == (20,)
