import pytest
from aitm_core.providers.githost import ProtectionRules
from test_host import Exchange, scope


def provider():
    from aitm_github.githost import GitHub
    from aitm_github.host import Host

    ex = Exchange()
    return GitHub(Host(scope(), ex, lambda *_: False)), ex


def test_protection_requires_effective_evidence():
    from aitm_github.host import Failure

    github, ex = provider()
    branch = github.default_branch(scope().repository)
    assert branch.ref.name == "refs/heads/main"
    ex.handler = lambda *args: (_ for _ in ()).throw(Failure(403, {}))
    assert github.protect_branch(branch, ProtectionRules()).status == "manual"
    ex.handler = lambda *args: [
        {"type": t}
        for t in (
            "deletion",
            "non_fast_forward",
            "required_linear_history",
            "pull_request",
        )
    ]
    assert (
        github.protect_branch(branch, ProtectionRules(require_pull_request=True)).status
        == "manual"
    )
    with pytest.raises(ValueError):
        github.default_branch("x/foreign")
    assert not any(c[0] != "GET" for c in ex.calls)


def test_ref_identity_and_safe_links():
    gh, ex = provider()
    ref = gh.default_branch(scope().repository)
    ex.handler = lambda *args: dict(
        ref="refs/heads/main", object=dict(type="commit", sha="a" * 40)
    )
    assert gh.fetch_candidate(ref).observation.observed_commit == "a" * 40
    ex.handler = lambda *args: dict(
        ref="refs/heads/other", object=dict(type="commit", sha="a" * 40)
    )
    assert gh.fetch_candidate(ref).status != "observed"
    assert gh.file_url(ref, "docs/a b.md").endswith("/main/docs/a%20b.md")
    with pytest.raises(ValueError):
        gh.file_url(ref, "../outside")
    with pytest.raises(ValueError):
        gh.commit_url("other/repo", "a" * 40)


def test_fetch_forbidden_and_throttle():
    from aitm_github.host import Failure

    gh, ex = provider()
    branch = gh.default_branch(scope().repository)
    for headers, status in [({}, "unsupported"), ({"retry-after": "15"}, "pending")]:

        def fail(*args):
            raise Failure(403, headers)

        ex.handler = fail
        result = gh.fetch_candidate(branch)
        assert result.status == status
        if headers:
            assert "15" in result.evidence
