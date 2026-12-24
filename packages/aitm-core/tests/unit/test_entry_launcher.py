"""Only an approved plan entry can use the installed child issuer."""

import sys
from types import SimpleNamespace as NS
from unittest.mock import Mock

import pytest

from aitm_core.cli import app, decompose, stories
from tests.unit.test_c21_workflow import boundary as boundary


@pytest.mark.parametrize(
    "route,module",
    [(("decompose",), decompose), (("graduate", "resume"), stories)],
)
def test_one_invocation(monkeypatch, route, module):
    handle = Mock(return_value=stories._unavailable("held"))
    monkeypatch.setattr(module, "handle", handle)
    monkeypatch.setattr(sys, "argv", ["aitm", *route, "1"])
    issuer = object()
    assert app.main(plan_entry_issuer=issuer) != 0
    handle.assert_called_once_with(route, ("1",), plan_entry_issuer=issuer)
    handle.reset_mock()
    assert app.main() != 0
    handle.assert_called_once_with(route, ("1",))


def test_reader_only_on_entry_resume(monkeypatch):
    issuer, reader = object(), object()
    handle = Mock(return_value=stories._unavailable("held"))
    monkeypatch.setattr(stories, "handle", handle)
    monkeypatch.setattr(decompose, "handle", handle)
    monkeypatch.setattr(sys, "argv", ["aitm", "decompose", "1"])
    assert app.main(plan_entry_issuer=issuer, projection_reader=reader) != 0
    handle.assert_not_called()
    monkeypatch.setattr(sys, "argv", ["aitm", "graduate", "resume", "op"])
    app.main(plan_entry_issuer=issuer, projection_reader=reader)
    handle.assert_called_once_with(
        ("graduate", "resume"),
        ("op",),
        plan_entry_issuer=issuer,
        projection_reader=reader,
    )


def test_mixed_authority(monkeypatch):
    handle = Mock()
    monkeypatch.setattr(stories, "handle", handle)
    monkeypatch.setattr(sys, "argv", ["aitm", "graduate", "resume", "op"])
    assert app.main(plan_entry_issuer=object(), draft_issuer=object()) != 0
    handle.assert_not_called()


@pytest.mark.parametrize("existing", [None, NS(issue=NS(number=2))])
def test_refuse_before_reservation_or_replay(monkeypatch, existing):
    install = NS(
        issuer=NS(backlog="github"),
        code_repository="example/repo",
        code_remote_ref="refs/heads/trunk",
    )
    monkeypatch.setattr(decompose, "_active_installation", lambda repo: (install, None))
    monkeypatch.setattr(decompose, "Repository", Mock())
    monkeypatch.setattr(decompose, "GraduationService", Mock())
    monkeypatch.setattr(decompose, "install_entry_finalizer", Mock())
    authority = Mock()
    monkeypatch.setattr(decompose, "IdentityAuthority", authority)
    intent = object()
    monkeypatch.setattr(
        decompose, "prepare_entry", lambda *a: (None, intent, None, existing)
    )
    grant = Mock()
    grant.allows.return_value = False
    result = decompose.handle(
        ("decompose",),
        ("1", "--expected-plan", "x", "--entry", "first"),
        plan_entry_issuer=grant,
    )
    assert result.local == "unavailable"
    grant.allows.assert_called_once_with(intent)
    authority.assert_not_called()


@pytest.mark.parametrize("args", [["graduate"], ["decompose", "reconcile"]])
def test_entry_authority_cannot_issue_draft_or_reconcile(monkeypatch, args):
    handler = Mock()
    monkeypatch.setattr(stories, "handle", handler)
    monkeypatch.setattr(decompose, "handle", handler)
    monkeypatch.setattr(sys, "argv", ["aitm", *args])
    assert app.main(plan_entry_issuer=object()) != 0
    handler.assert_not_called()


def test_installed_entry_recovery_uses_original_claim(tmp_path, monkeypatch, boundary):
    from dataclasses import replace

    from aitm_core.models.config import BacklogIssuer
    from aitm_core.providers.backlog import IssueRef
    from aitm_core.providers.identity import IdentityAuthority
    from tests.support import planning_repository
    from tests.support.c20 import Issuer
    from tests.unit import test_c21_workflow as workflow
    from tests.unit.test_c72 import ENTRIES
    from tests.unit.test_c75_workflow import publish_parent

    issuer = BacklogIssuer(
        backlog="github", backlog_repository="example/trial", numbering_namespace="42"
    )
    settings = planning_repository.settings_at
    monkeypatch.setattr(
        planning_repository,
        "settings_at",
        lambda root: (
            settings(root)
            .replace("fixture-issues", "example/trial")
            .replace('backlog = "local"', 'backlog = "github"')
            .replace("fixture-ids", "42")
        ),
    )
    install = workflow.installation
    monkeypatch.setattr(
        workflow, "installation", lambda *args: replace(install(*args), issuer=issuer)
    )
    repo, allocate, (seed,) = workflow.shared_fixture(tmp_path, boundary, "epic")
    allocator = allocate(repo)
    service = allocator.service
    intent = workflow.intent(allocator, seed, "root").model_copy(
        update={"kind": "epic"}
    )
    parent = Issuer(issuer)
    parent.issue = IssueRef(issuer=issuer, number=1)
    authority = IdentityAuthority(service.installation, parent)
    assert (
        stories._external(service, authority, authority.reserve_identity(intent)).issue
        == 1
    )
    digest = publish_parent(repo, 1, service.policy().policy, ENTRIES, 1)
    monkeypatch.chdir(repo.root)
    for module in (stories, decompose):
        monkeypatch.setattr(module, "Repository", lambda *_: repo)
    provider = Issuer(issuer)
    provider.allows = lambda i: i.parent == 1 and i.source.plan_digest == digest
    provider.lose_reply = True
    args = (
        "1",
        "--entry",
        "first",
        "--expected-plan",
        digest,
        "--target",
        intent.delivery_target.ref,
    )
    before = repo.tip()
    assert (
        decompose.handle(
            ("decompose",), args, plan_entry_issuer=provider, local_authority=allocator
        ).local
        == "unavailable"
    )
    assert (
        decompose.handle(
            ("decompose",), args, plan_entry_issuer=provider, identity_provider=provider
        ).local
        == "unavailable"
    )
    assert repo.tip() == before
    pending = decompose.handle(("decompose",), args, plan_entry_issuer=provider)
    assert pending.publication == "pending", pending
    assert len(provider.sent) == 1
    resume = ("graduate", "resume")
    operation = (pending.operation_id,)
    assert (
        stories.handle(
            resume, operation, plan_entry_issuer=provider, draft_issuer=provider
        ).local
        == "unavailable"
    )
    recovered = stories.handle(resume, operation, plan_entry_issuer=provider)
    assert recovered.issue == 42 and recovered.publication == "verified", recovered
    tip = repo.tip()
    assert (
        decompose.handle(("decompose",), args, plan_entry_issuer=provider).issue == 42
    )
    assert (
        repo.tip() == tip
        and provider.sent == provider.observed
        and len(provider.sent) == 1
    )
    reader = Mock()
    reader.resolve.return_value = None
    for conflict in ({"local_authority": allocator}, {"identity_provider": provider}):
        held = stories.handle(
            resume,
            operation,
            plan_entry_issuer=provider,
            projection_reader=reader,
            **conflict,
        )
        assert held.local == "unavailable"
    reader.resolve.assert_not_called()
    replay = stories.handle(
        resume, operation, plan_entry_issuer=provider, projection_reader=reader
    )
    assert replay.issue == 42 and replay.pending == recovered.pending
    reader.resolve.assert_called_once()
    binding = reader.resolve.call_args.args[0]
    assert binding.issue == 42 and binding.operation == pending.operation_id
    assert repo.tip() == tip and len(provider.sent) == 1
    reader.reset_mock()
    changed = {**ENTRIES, "first": {**ENTRIES["first"], "deliverable": "Changed scope"}}
    publish_parent(repo, 1, service.policy().policy, changed, 2)
    updated = repo.tip()
    stale = stories.handle(
        resume, operation, plan_entry_issuer=provider, projection_reader=reader
    )
    reader.resolve.assert_not_called()
    assert stale.local != "completed"
    assert repo.tip() == updated and len(provider.sent) == 1
