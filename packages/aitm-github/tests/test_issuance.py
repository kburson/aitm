"""Exercise the explicit Core issuer without any GitHub transport."""

import pytest
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.binding import EntityRef
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.identity import DraftSource
from aitm_core.providers.backlog import GraduationIntent, IdentityReservation
from aitm_core.providers.identity import DispatchClaim
from test_backlog import issue
from test_host import Exchange, scope

from aitm_github.backlog import Backlog
from aitm_github.host import Host
from aitm_github.issuance import DraftIssuer

TARGET = DeliveryTarget(repository=scope().repository, ref="refs/heads/trunk")
SOURCE = DraftSource(
    entity=EntityRef(
        identity="draft-a",
        document=".aitm/drafts/2026-12/20261223-1100-example/draft.md",
    ),
    snapshot=SourceSnapshot(commit="a" * 40, tree="b" * 40),
    draft_tree="c" * 40,
    document_digest="d" * 64,
)
CLAIM = DispatchClaim(key=SOURCE.semantic_key, generation=1, token="sender")


class Server(Exchange):
    def __init__(self):
        super().__init__()
        self.handler = self.respond
        self.sent = []
        self.rows = []
        self.claims = {}
        self.hidden = False
        self.lose = False

    def claim(self, key, request):
        if key in self.claims:
            return False
        self.claims[key] = request
        return True

    def provider(self):
        host = Host(scope(), self, self.claim)
        return DraftIssuer(host, reservation(Backlog(host)).intent, lambda: True)

    def respond(self, method, path, data):
        root = f"repos/{scope().repository}/issues"
        if method == "POST":
            assert path == root and self.claims
            self.sent.append(data)
            self.rows.append(issue(len(self.rows) + 1) | data)
            if self.lose:
                raise TimeoutError("response lost")
            return self.rows[-1]
        assert method == "GET"
        if path == root + "?state=all&per_page=100":
            return [] if self.hidden else self.rows
        assert path == root + "/1"
        return self.rows[0]


def reservation(provider, **changes):
    values = dict(
        operation_id="graduate",
        issuer=provider.issuer,
        shared=True,
        source=SOURCE,
        delivery_target=TARGET,
    )
    return IdentityReservation(
        intent=GraduationIntent(**(values | changes)), key=SOURCE.semantic_key
    )


def test_lost_response_is_observed_without_a_second_send():
    server = Server()
    request = reservation(server.provider())
    server.lose = True
    result = server.provider().dispatch(request, CLAIM)
    assert result.status == "uncertain" and result.issue is None
    server.hidden = True
    poll = server.provider().observe(request, CLAIM)
    assert poll.result.status == "uncertain" and poll.fence_proof is None
    assert server.provider().dispatch(request, CLAIM).issue is None
    server.hidden = False
    for _ in range(2):
        observed = server.provider().observe(request, CLAIM)
        assert observed.claim == CLAIM.token and observed.result.reservation == request
        assert observed.result.issue.number == 1
    assert len(server.sent) == len(server.rows) == len(server.claims) == 1


def test_empty_observation_never_claims_or_sends():
    server = Server()
    p = server.provider()
    assert p.observe(reservation(p), CLAIM).result.status == "uncertain"
    assert not server.claims and not server.sent


@pytest.mark.parametrize(
    "case",
    ["issuer", "repo", "ref", "parent", "local", "reservation", "claim", "generation"],
)
def test_wrong_scope_fails_before_transport(case):
    server = Server()
    p = server.provider()
    request = reservation(
        p,
        **{
            "issuer": dict(
                issuer=p.issuer.model_copy(update={"numbering_namespace": "43"})
            ),
            "repo": dict(
                delivery_target=DeliveryTarget(
                    repository="foreign/example", ref=TARGET.ref
                )
            ),
            "ref": dict(
                delivery_target=DeliveryTarget(
                    repository=TARGET.repository, ref="refs/heads/other"
                )
            ),
            "parent": dict(parent=1),
            "local": dict(shared=False),
        }.get(case, {}),
    )
    if case == "reservation":
        request = request.model_copy(update={"key": "other"})
    claim = CLAIM.model_copy(
        update={"claim": dict(key="other"), "generation": dict(generation=2)}.get(
            case, {}
        )
    )
    assert p.dispatch(request, claim).status == "unsupported"
    assert p.observe(request, claim).result.status == "unsupported"
    assert not server.calls and not server.claims


@pytest.mark.parametrize(
    "case",
    [
        "ambiguous",
        "full",
        "wrong-user",
        "wrong-claim",
        "wrong-repo",
        "foreign-project",
        "malformed",
        "unavailable",
    ],
)
def test_conflicts_never_supply_issuance_or_a_resend_fence(case):
    server = Server()
    p = server.provider()
    request = reservation(p)
    created = p.dispatch(request, CLAIM)
    assert created.status == "issued" and created.issue.number == 1
    claim = CLAIM
    if case == "ambiguous":
        server.rows.append(server.rows[0].copy())
    if case == "full":
        server.rows *= 100
    if case == "wrong-user":
        server.rows[0]["user"]["id"] = 8
    if case == "wrong-claim":
        claim = CLAIM.model_copy(update={"token": "other"})
    if case == "wrong-repo":
        server.rows[0]["repository_url"] = "other"
    if case == "foreign-project":
        server.project["id"] = "other"
    if case == "malformed":
        server.rows = [None]
    if case == "unavailable":
        server.repo["archived"] = True
    obs = p.observe(request, claim)
    assert obs.result.issue is None and obs.fence_proof is None
    assert len(server.sent) == 1


@pytest.mark.parametrize("change", ["expired", "kind", "snapshot", "during-read"])
def test_approval_is_specific_and_must_remain_active(change):
    from dataclasses import replace

    server = Server()
    provider = server.provider()
    request = reservation(provider)
    if change == "kind":
        request = reservation(provider, kind="epic")
    if change == "snapshot":
        request = reservation(
            provider,
            source=SOURCE.model_copy(
                update={"snapshot": SourceSnapshot(commit="f" * 40, tree="b" * 40)}
            ),
        )
    provider = replace(
        provider,
        active=lambda: (
            change != "expired" and not (change == "during-read" and server.calls)
        ),
    )
    assert provider.dispatch(request, CLAIM).status != "issued"
    assert not server.claims and not server.sent


def entry_request(server):
    from aitm_core.models.identity import FrozenFinalization
    from aitm_core.models.plan_entry import PlanEntrySource, SourceDescription

    source = PlanEntrySource(
        parent=478,
        entry_key="first",
        design_digest="d" * 64,
        plan_digest="a" * 64,
        entry_digest="b" * 64,
        descriptor=SourceDescription(title="Child", scope="test"),
    )
    intent = GraduationIntent(
        operation_id="prepare",
        issuer=server.provider().issuer,
        shared=True,
        parent=478,
        source=source,
        delivery_target=TARGET,
        finalization=FrozenFinalization(
            kind="core.graduation.plan-entry",
            version=1,
            related_preconditions=(),
            payload_base64="e30=",
        ),
    )
    return IdentityReservation(intent=intent, key=source.semantic_key), DispatchClaim(
        key=source.semantic_key, generation=1, token="child"
    )


def test_plan_entry_timeout_hidden_recovery_and_ambiguity():
    from aitm_github.issuance import PlanEntryIssuer

    server = Server()
    req, claim = entry_request(server)
    assert server.provider().dispatch(req, claim).status == "unsupported"
    p = PlanEntryIssuer(server.provider().host, req.intent, lambda: True)
    sent = req.model_copy(
        update={"intent": req.intent.model_copy(update={"operation_id": "send"})}
    )
    server.lose = True
    assert p.dispatch(sent, claim).status == "uncertain"
    server.hidden = True
    assert p.observe(sent, claim).result.issue is None
    assert p.dispatch(sent, claim).issue is None
    assert p.dispatch(req, claim).issue is None
    server.hidden = False
    assert p.observe(sent, claim).result.issue.number == 1
    server.rows *= 2
    assert p.observe(sent, claim).result.issue is None
    assert len(server.sent) == len(server.claims) == 1
    assert server.sent[0]["body"].startswith("<!-- aitm.plan-entry/v1 ")


@pytest.mark.parametrize(
    "case",
    [
        "draft",
        "parent",
        "plan",
        "entry",
        "design",
        "finalization",
        "target",
        "kind",
        "unapproved",
        "version",
    ],
)
def test_plan_entry_refuses_changed_authority(case):
    from aitm_github.issuance import PlanEntryIssuer

    server = Server()
    req, claim = entry_request(server)
    expected = req.intent
    values = {
        "parent": dict(parent=9),
        "finalization": dict(finalization=None),
        "kind": dict(kind="epic"),
        "target": dict(delivery_target=None),
        "version": dict(
            finalization=expected.finalization.model_copy(update={"version": 2})
        ),
    }.get(case, {})
    if case in ("design", "plan", "entry"):
        values = dict(
            source=expected.source.model_copy(update={case + "_digest": "e" * 64})
        )
    if case == "entry":
        values["source_digest"] = "e" * 64
    if case == "draft":
        req, claim = reservation(server.provider()), CLAIM
    intent = req.intent.model_copy(update=values)
    req = req.model_copy(update={"intent": intent})
    if case == "unapproved":
        expected = expected.model_copy(update={"kind": "defect"})
    elif case not in ("design", "plan", "entry"):
        expected = intent
    issuer = PlanEntryIssuer(server.provider().host, expected, lambda: True)
    assert issuer.dispatch(req, claim).status == "unsupported"
    assert issuer.observe(req, claim).result.status == "unsupported"
    assert not server.calls and not server.claims


def test_entry_expiry_at_send_consumes_no_claim():
    from aitm_github.issuance import PlanEntryIssuer

    server = Server()
    req, claim = entry_request(server)
    active = iter([True, False])
    p = PlanEntryIssuer(server.provider().host, req.intent, lambda: next(active))
    assert p.dispatch(req, claim).issue is None
    assert not server.sent and not server.claims
