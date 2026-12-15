from base64 import b64encode
from hashlib import sha256

import pytest
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.providers.githost import DeliveryRequest, ReviewRequest
from test_githost import provider

BASE = "b" * 40
HEAD = "a" * 40
TREE = "c" * 40
MERGE = "d" * 40
TESTED = "e" * 40
POLICY = "f" * 64


def side(branch, sha):
    return dict(repo=dict(id=42), ref=branch, sha=sha)


@pytest.fixture
def proof():
    from aitm_github.evidence import Binding, Check

    github, ex = provider()
    target = github.default_branch("example/aitm-m2-524-fixture")
    binding = Binding(
        "attempt",
        "worker",
        "trial",
        7,
        42,
        "topic",
        HEAD,
        TREE,
        "main",
        BASE,
        POLICY,
        "marker",
        7,
    )
    ci = Check(
        8,
        9,
        10,
        1,
        11,
        "proof",
        ".github/workflows/fixture.yml",
        sha256(b"workflow").hexdigest(),
        TESTED,
        TREE,
    )
    pr = dict(
        id=42,
        number=7,
        head=side("topic", HEAD),
        base=side("main", BASE),
        body="marker",
        draft=True,
        state="open",
        user=dict(id=7),
        merge_commit_sha=TESTED,
        merged=False,
    )
    run = dict(
        id=9,
        workflow_id=8,
        run_attempt=1,
        event="pull_request",
        head_sha=HEAD,
        path=ci.path,
        conclusion="success",
        status="completed",
        repository=dict(id=42),
        pull_requests=[pr],
    )
    job = dict(
        id=10,
        run_id=9,
        run_attempt=1,
        name="proof",
        status="completed",
        conclusion="success",
        head_sha=HEAD,
        check_run_url="https://api.github.com/repos/example/aitm-m2-524-fixture/check-runs/10",
    )
    check = job | dict(app=dict(id=11))

    def commit(sha):
        return dict(
            sha=sha, tree=dict(sha=TREE), parents=[dict(sha=BASE), dict(sha=HEAD)]
        )

    rows = {
        "pulls/7": pr,
        "actions/runs/9": run,
        "actions/jobs/10": job,
        "check-runs/10": check,
        "git/commits/" + TESTED: commit(TESTED),
        "git/commits/" + HEAD: commit(HEAD),
        "git/commits/" + MERGE: commit(MERGE),
        "contents/" + ci.path + "?ref=" + TESTED: dict(
            encoding="base64", content=b64encode(b"workflow").decode()
        ),
        "git/ref/heads/main": dict(
            ref="refs/heads/main", object=dict(type="commit", sha=BASE)
        ),
        "git/ref/heads/topic": dict(
            ref="refs/heads/topic", object=dict(type="commit", sha=HEAD)
        ),
        "pulls?state=all&head=example%3Atopic&base=main&per_page=100": [pr],
        "actions/workflows/8/runs?event=pull_request&head_sha="
        + HEAD
        + "&per_page=100": dict(total_count=1, workflow_runs=[run]),
    }
    ex.handler = lambda m, p, d: rows[
        p.removeprefix("repos/example/aitm-m2-524-fixture/")
    ]
    request = ReviewRequest(
        attempt="attempt",
        source=SourceSnapshot(commit=HEAD, tree=TREE),
        target=target,
        target_commit=BASE,
        policy_digest=POLICY,
    )
    github.bind(binding, ci, lambda *_: f"TESTED 42 9 1 {TESTED} {TREE} {BASE} {HEAD}")
    return github, request, rows


def test_live_review_and_two_parent_readback(proof):
    gh, request, rows = proof
    review = gh.observe_review(request)
    assert review.status == "verified"
    assert gh.draft().number == 7
    rows["pulls/7"].update(
        merged=True, state="closed", draft=False, merge_commit_sha=MERGE
    )
    rows["git/ref/heads/main"]["object"]["sha"] = MERGE
    delivery = DeliveryRequest(
        **request.model_dump(exclude={"target", "source"}),
        target=request.target,
        source=request.source,
    )
    assert gh.observe_delivery(delivery).status == "verified"
    rows["actions/runs/9"]["pull_requests"] = []
    assert gh.observe_delivery(delivery).status == "rejected"
    gh.bind(gh.binding, gh.ci, gh.log, prior=review)
    assert gh.observe_delivery(delivery).status == "verified"
    rows["actions/runs/9"]["pull_requests"] = [dict(id=0, number=1)]
    assert gh.observe_delivery(delivery).status == "rejected"
    rows["actions/runs/9"]["pull_requests"] = []
    rows["git/ref/heads/main"]["object"]["sha"] = HEAD
    assert gh.observe_delivery(delivery).status == "rejected"
    rows["git/ref/heads/main"]["object"]["sha"] = MERGE
    rows["git/commits/" + MERGE]["parents"].reverse()
    assert gh.observe_delivery(delivery).status == "rejected"


@pytest.mark.parametrize(
    "change",
    [
        "app",
        "workflow",
        "attempt",
        "tree",
        "foreign",
        "duplicate",
        "head",
        "log",
        "cancelled",
        "skipped",
        "action_required",
        "pending",
        "neutral",
        "failure",
    ],
)
def test_exact_host_evidence_required(proof, change):
    gh, request, rows = proof
    if change == "app":
        rows["check-runs/10"]["app"]["id"] = 0
    elif change == "workflow":
        rows["actions/runs/9"]["workflow_id"] = 2
    elif change == "attempt":
        request = request.model_copy(update={"attempt": "foreign"})
    elif change == "tree":
        rows["git/commits/" + TESTED]["tree"]["sha"] = HEAD
    elif change == "foreign":
        rows["pulls/7"]["head"]["repo"]["id"] = 43
    elif change == "duplicate":
        next(v for k, v in rows.items() if k.startswith("pulls?")).append(
            rows["pulls/7"]
        )
    elif change == "head":
        rows["git/ref/heads/topic"]["object"]["sha"] = TREE
    elif change == "log":
        gh.log = lambda *_: "wrong"
    else:
        rows["check-runs/10"]["conclusion"] = change
    assert gh.observe_review(request).status != "verified"


def test_pending_work_and_default_target(proof):
    gh, request, rows = proof
    run = rows["actions/runs/9"]
    run.update(status="queued", conclusion=None)
    assert gh.observe_review(request).status == "pending"
    run.update(status="completed", conclusion="success")
    gh.host.exchange.repo["default_branch"] = "elsewhere"
    assert gh.observe_review(request).status == "rejected"
