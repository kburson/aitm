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
