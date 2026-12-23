"""Read-only, point-in-time verification with a scripted GitHub exchange."""

from dataclasses import replace

import pytest
from aitm_core.providers.githost import ProtectionRules, ProtectResult, RemoteRef
from aitm_core.store.refs import RefIdentity

from aitm_github.host import Failure
from aitm_github.protection import PlanningProtection

NAME = "example/repo"
REF = "refs/heads/planning"
TIP = "b" * 40
TARGET = RemoteRef(repository=NAME, ref=RefIdentity(REF), remote="origin")
RULES = ProtectionRules()


class Exchange:
    def __init__(self):
        self.calls = []
        self.viewer = {"databaseId": 17}
        self.repo = dict(
            databaseId=23,
            nameWithOwner=NAME,
            viewerPermission="ADMIN",
            isPrivate=False,
            isArchived=False,
            branchProtectionRules=dict(
                totalCount=0, nodes=[], pageInfo=dict(hasNextPage=False)
            ),
            ref=dict(name="planning", target=dict(oid=TIP), branchProtectionRule=None),
        )
        self.graph = {"data": dict(viewer=self.viewer, repository=self.repo)}
        rules = [
            dict(type=t)
            for t in ("deletion", "required_linear_history", "non_fast_forward")
        ]
        self.rows = [
            dict(
                r, ruleset_id=72, ruleset_source=NAME, ruleset_source_type="Repository"
            )
            for r in rules
        ]
        self.detail = dict(
            id=72,
            source=NAME,
            source_type="Repository",
            target="branch",
            enforcement="active",
            current_user_can_bypass="never",
            bypass_actors=[],
            conditions=dict(ref_name=dict(include=[REF], exclude=[])),
            rules=rules,
            updated_at="2026-12-01T00:00:00Z",
        )

    def __call__(self, method, path, body):
        self.calls.append((method, path))
        if path == "graphql":
            assert method == "POST" and body["query"].lstrip().startswith("query ")
            assert "mutation" not in body["query"] and REF in body["query"]
            assert body["variables"] == {"owner": "example", "name": "repo"}
            return self.graph
        assert method == "GET" and body is None
        return {
            f"repos/{NAME}/rules/branches/planning?per_page=100": self.rows,
            f"repos/{NAME}/rulesets/72": self.detail,
        }[path]


def provider(exchange):
    return PlanningProtection(NAME, 23, 17, False, TIP, 72, exchange)


def held(result):
    assert result.status == "manual" and result.instructions


@pytest.mark.parametrize("private", [True, False])
def test_exact_snapshot_and_fresh_read(private):
    ex = Exchange()
    ex.repo["isPrivate"] = private
    p = replace(provider(ex), private=private)
    result = p.protect_branch(TARGET, RULES)
    assert result.status == "already-protected"
    assert result.target == TARGET and result.rules == RULES
    assert TIP in str(result.evidence) and "72" in str(result.evidence)
    assert [m for m, _ in ex.calls] == ["POST", "GET", "GET", "POST"] * 2
    assert result == p.protect_branch(TARGET, RULES)
    ex.repo["ref"]["target"]["oid"] = "c" * 40
    held(p.protect_branch(TARGET, RULES))


@pytest.mark.parametrize(
    "change",
    [
        {"repository": "../repo"},
        {"repository": "x/.."},
        {"repository": "x/repo?"},
        {"actor_id": True},
        {"repository_id": 0},
        {"ruleset_id": -1},
        {"private": 0},
        {"expected_tip": "HEAD"},
    ],
)
def test_invalid_pin_never_reads(change):
    ex = Exchange()
    with pytest.raises(ValueError):
        replace(provider(ex), **change)
    assert not ex.calls


def test_out_of_scope_never_reads():
    ex = Exchange()
    p = provider(ex)
    for target in [
        TARGET.model_copy(update=x)
        for x in (
            {"repository": "x/foreign"},
            {"remote": "elsewhere"},
            {"ref": RefIdentity("refs/heads/main")},
        )
    ]:
        held(p.protect_branch(target, RULES))
    held(p.protect_branch(TARGET, ProtectionRules(require_pull_request=True)))
    assert not ex.calls


@pytest.mark.parametrize(
    "path,value",
    [
        ("viewer.databaseId", 19),
        ("repo.databaseId", 27),
        ("repo.nameWithOwner", "x/y"),
        ("repo.isPrivate", True),
        ("repo.isArchived", True),
        ("repo.viewerPermission", "READ"),
        ("repo.ref.name", "other"),
        ("repo.ref.branchProtectionRule", {}),
        ("repo.branchProtectionRules.totalCount", 1),
        ("repo.branchProtectionRules.pageInfo.hasNextPage", True),
        ("graph.errors", [{}]),
        ("graph.errors", {}),
        ("rows.0.ruleset_id", 73),
        ("rows.1.ruleset_source", "other"),
        ("rows.2.ruleset_source_type", "Organization"),
        ("rows.0.type", "pull_request"),
        ("detail.id", 73),
        ("detail.source", "other"),
        ("detail.source_type", "Organization"),
        ("detail.target", "tag"),
        ("detail.enforcement", "evaluate"),
        ("detail.current_user_can_bypass", "always"),
        ("detail.bypass_actors", [{}]),
        ("detail.conditions.ref_name.exclude", ["x"]),
        ("detail.conditions.ref_name.include", ["~ALL"]),
        ("detail.rules.0.parameters", {}),
        ("detail.rules.1.type", "deletion"),
    ],
)
def test_conflicting_evidence(path, value):
    ex = Exchange()
    name, *keys, field = path.split(".")
    row = getattr(ex, name)
    for k in keys:
        row = row[int(k)] if isinstance(row, list) else row[k]
    row[field] = value
    held(provider(ex).protect_branch(TARGET, RULES))


@pytest.mark.parametrize(
    "case",
    [
        "missing",
        "extra",
        "page",
        "null",
        "hidden",
        "change",
        "advance",
        "denied",
        "timeout",
        "transport",
    ],
)
def test_incomplete_or_unstable(case):
    ex = Exchange()
    if case == "missing":
        ex.rows.pop()
    if case == "extra":
        ex.rows.append(ex.rows[0])
    if case == "page":
        ex.rows *= 34
    if case == "hidden":
        del ex.detail["bypass_actors"]

    def exchange(*args):
        if case == "denied":
            raise Failure(403, {})
        if case == "transport":
            raise RuntimeError("secret")
        if case == "timeout":
            raise TimeoutError("secret")
        if case == "null":
            return None
        if case == "change" and len(ex.calls) == 6:
            ex.detail["updated_at"] = "2026-12-02T00:00:00Z"
        if case == "advance" and len(ex.calls) == 7:
            ex.repo["ref"]["target"]["oid"] = "c" * 40
        return ex(*args)

    result = provider(exchange).protect_branch(TARGET, RULES)
    held(result)
    assert "secret" not in str(result)


class PrivateExchange:
    def __init__(self):
        self.calls = []
        self.repo = dict(
            id=23,
            full_name=NAME,
            private=True,
            archived=False,
            owner=dict(type="User", login="example"),
            permissions=dict(admin=True),
        )
        self.sha = TIP
        self.failures = {}

    def __call__(self, method, path, body):
        self.calls.append((method, path, body))
        if path == "user":
            return {"id": 17}
        if path == f"repos/{NAME}":
            return self.repo
        if path.endswith("/git/ref/heads/planning"):
            return {"ref": REF, "object": {"type": "commit", "sha": self.sha}}
        failure = self.failures.get(path.split(NAME + "/")[-1])
        if failure is not None:
            if isinstance(failure, Exception):
                raise failure
            return failure
        from aitm_github.protection import ProtectionFailure

        raise ProtectionFailure(
            403,
            {},
            "Upgrade to GitHub Pro or make this repository public to enable this feature.",
        )


def inspect(ex):
    return replace(provider(ex), private=True, ruleset_id=None).inspect_protection(
        TARGET, RULES
    )


def test_positive_plan_evidence_requires_both_controls_and_exact_reads():
    ex = PrivateExchange()
    result = inspect(ex)
    if "limitation" not in ProtectResult.model_fields:
        held(result)
        return
    assert result.status == "unsupported" and result.limitation.actor == "17"
    assert result.limitation.tip == TIP
    assert "GitHub Pro" in str(result.instructions) and "public" in str(
        result.instructions
    )
    assert (
        ex.calls
        == [
            ("GET", path, None)
            for path in (
                "user",
                f"repos/{NAME}",
                f"repos/{NAME}/git/ref/heads/planning",
                f"repos/{NAME}/rulesets",
                f"repos/{NAME}/branches/planning/protection",
            )
        ]
        * 2
    )


@pytest.mark.parametrize(
    "failure",
    [Failure(403, {}), TimeoutError("private token"), {}, [], Failure(429, {})],
)
def test_partial_or_unknown_never_qualifies(failure):
    ex = PrivateExchange()
    ex.failures["branches/planning/protection"] = failure
    r = inspect(ex)
    held(r)
    assert "private token" not in str(r)


def test_private_scope_and_upgrade():
    from aitm_github.protection import ProtectionFailure

    ex = PrivateExchange()
    for status, headers, message in [
        (403, {}, "denied"),
        (
            403,
            {"retry-after": "10"},
            "Upgrade to GitHub Pro or make this repository public to enable this feature.",
        ),
        (404, {}, "missing"),
    ]:
        ex.failures["rulesets"] = ProtectionFailure(status, headers, message)
        held(inspect(ex))
    ex.failures["rulesets"] = []
    result = inspect(ex)
    held(result)
    if "limitation" in ProtectResult.model_fields:
        assert result.invalidate_acceptance
    ex.failures.clear()
    ex.sha = "c" * 40
    held(inspect(ex))
    ex.sha = TIP
    ex.repo["permissions"]["admin"] = False
    result = inspect(ex)
    held(result)
    if "limitation" in ProtectResult.model_fields:
        assert result.invalidate_acceptance
    ex.repo["permissions"]["admin"] = True
    ex.repo["owner"]["type"] = "Organization"
    held(inspect(ex))


def test_protected_inspection_and_second_read_drift():
    assert (
        provider(Exchange()).inspect_protection(TARGET, RULES).status
        == "already-protected"
    )
    ex = PrivateExchange()

    def drift(*args):
        if len(ex.calls) == 6:
            ex.repo["id"] = 91
        return ex(*args)

    held(inspect(drift))


@pytest.mark.parametrize(
    "change",
    [
        "read",
        "disabled",
        "no-rules",
        "partial",
        "malformed",
        "malformed-extra",
        "bad-parameters",
        "classic",
        "public",
        "timeout",
    ],
)
def test_pinned_disqualification_cannot_reactivate_consent(change):
    ex = Exchange()
    ex.repo["isPrivate"] = change != "public"
    if change == "read":
        ex.repo["viewerPermission"] = "READ"
    if change == "disabled":
        ex.detail["enforcement"] = "disabled"
    if change == "partial":
        ex.rows.pop()
        ex.detail["rules"].pop()
    if change == "malformed":
        ex.rows = [{"type": "deletion"}]
    if change == "malformed-extra":
        ex.rows.append({"type": "deletion"})
    if change == "bad-parameters":
        ex.rows.append(dict(ex.rows[0], parameters="invalid"))
    if change == "classic":
        ex.repo["ref"]["branchProtectionRule"] = {"id": "bound"}
    if change == "no-rules":
        ex.rows.clear()

    def request(*args):
        if change == "timeout":
            raise TimeoutError()
        return ex(*args)

    result = replace(provider(request), private=True).inspect_protection(TARGET, RULES)
    held(result)
    if "limitation" in ProtectResult.model_fields:
        assert result.invalidate_acceptance is (
            change not in ("timeout", "malformed", "malformed-extra", "bad-parameters")
        )


@pytest.mark.parametrize(
    "setting",
    [
        "layered",
        "parameterized",
        "organization",
        "replacement",
        "other-classic",
        "renamed",
        "transferred",
        {"current_user_can_bypass": "always"},
        {
            "bypass_actors": [
                {"actor_id": 5, "actor_type": "Team", "bypass_mode": "always"}
            ]
        },
        {"conditions": {"ref_name": {"include": [REF], "exclude": ["refs/heads/tmp"]}}},
        {"rules": [{"type": "deletion"}]},
    ],
)
def test_available_rules_retire_choice_even_when_policy_fails(tmp_path, setting):
    from types import SimpleNamespace as NS

    ex = Exchange()
    ex.repo["isPrivate"] = True
    if setting == "layered":
        ex.rows.append(dict(ex.rows[0], ruleset_id=73))
    elif setting == "parameterized":
        ex.rows.append(
            dict(
                ex.rows[0],
                type="required_status_checks",
                parameters={
                    "strict_required_status_checks_policy": True,
                    "required_status_checks": [{"context": "ci"}],
                },
            )
        )
    elif setting == "organization":
        ex.rows.append(
            dict(
                ex.rows[0],
                ruleset_source_type="Organization",
                ruleset_source="example",
                ruleset_id=81,
            )
        )
    elif setting == "replacement":
        ex.rows = [dict(r, ruleset_id=73) for r in ex.rows]
    elif setting == "renamed":
        ex.repo["nameWithOwner"] = "example/renamed"
    elif setting == "transferred":
        ex.repo["nameWithOwner"] = "new-owner/repo"
    elif setting == "other-classic":
        ex.repo["branchProtectionRules"].update(totalCount=1, nodes=[{"id": "R1"}])
    else:
        ex.detail.update(setting)
    pinned = replace(provider(ex), private=True)
    if "limitation" not in ProtectResult.model_fields:
        held(pinned.inspect_protection(TARGET, RULES))
        return
    from aitm_core.services import ServicePorts
    from aitm_core.setup.doctor import _planning_status
    from aitm_core.setup.protection import assess, path

    ctx = NS(
        repository=NS(common_directory=lambda: tmp_path, tip=lambda: NS(revision=TIP)),
        planning_repository=NAME,
        store=NS(store_uuid="trial", planning_remote="origin", planning_ref=REF),
    )
    restricted = replace(provider(PrivateExchange()), private=True, ruleset_id=None)
    policy = NS(
        config=NS(
            providers=NS(githost="github"),
            enforcement=NS(planning_protection="allow_acknowledgement"),
        )
    )
    assert not assess(ctx, restricted, provider="github", confirm=lambda *_: True)[1]
    assert path(ctx).exists()
    assert _planning_status(ctx, policy, ServicePorts(init_git_host=pinned))[1]
    assert not path(ctx).exists()
    assert _planning_status(ctx, policy, ServicePorts(init_git_host=restricted))[1]


@pytest.mark.parametrize("where", ["rulesets", "classic", "permission", "visibility"])
def test_unconfirmed_plan_change_does_not_erase_choice(where):
    ex = PrivateExchange()
    if where == "rulesets":
        ex.failures["rulesets"] = [{}]
    elif where == "classic":
        ex.failures["branches/planning/protection"] = {"url": None}
    elif where == "visibility":
        ex.repo["private"] = None
    else:
        ex.repo["permissions"]["admin"] = None
    result = inspect(ex)
    held(result)
    assert not getattr(result, "invalidate_acceptance", False)


@pytest.mark.parametrize("pinned", [True, False])
@pytest.mark.parametrize(
    "name", ["example/renamed", None, "invalid", "bad/..", "owner/repo/more", "", 42]
)
def test_canonical_name_change_requires_valid_observation(pinned, name):
    ex = Exchange() if pinned else PrivateExchange()
    key = "nameWithOwner" if pinned else "full_name"
    if name is None:
        del ex.repo[key]
    else:
        ex.repo[key] = name
    if pinned:
        ex.repo["isPrivate"] = True
        result = replace(provider(ex), private=True).inspect_protection(TARGET, RULES)
    else:
        result = inspect(ex)
    held(result)
    if "limitation" in ProtectResult.model_fields:
        assert result.invalidate_acceptance is (name == "example/renamed")


@pytest.mark.parametrize(
    "headers", [{}, {"Retry-After": "1"}, {"X-RateLimit-Remaining": "0"}]
)
def test_registered_private_reads(headers, monkeypatch):
    from importlib.metadata import PackageNotFoundError, version

    try:
        version("aitm-github")
    except PackageNotFoundError:  # Source-only checkout without wheel metadata.
        monkeypatch.setattr("aitm_github.version", lambda _: "0.2.0")
    from aitm_github import extension
    from aitm_github.host import configured
    from aitm_github.protection import planning_reads

    fixture = PrivateExchange()

    def get(path):
        if path.endswith(("/rulesets", "/branches/planning/protection")):
            return (
                403,
                headers,
                {
                    "message": "Upgrade to GitHub Pro or make this repository public to enable this feature."
                },
            )
        return 200, {}, fixture("GET", path, None)

    exchange = planning_reads(get)
    with pytest.raises(ValueError):
        exchange("POST", "graphql", {})
    with configured(replace(provider(exchange), private=True, ruleset_id=None)):
        result = extension().githost_factory().inspect_protection(TARGET, RULES)
    if headers or "limitation" not in ProtectResult.model_fields:
        held(result)
    else:
        assert result.limitation.actor == "17"
        assert "GitHub Free doesn’t support" in str(result.instructions)
