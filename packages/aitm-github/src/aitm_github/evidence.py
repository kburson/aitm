"""Bind coordinator-approved GitHub workflow observations to Core requests."""

import re
from base64 import b64decode
from dataclasses import asdict, dataclass
from hashlib import sha256
from urllib.parse import quote

from aitm_core.providers.githost import DeliveryResult, ReviewResult
from aitm_core.store.refs import RefIdentity

from .host import Unavailable, check
from .source import digest, positive


@dataclass(frozen=True)
class Binding:
    attempt: str
    role: str
    incarnation: str
    number: int
    pull_id: int
    branch: str
    head: str
    source_tree: str
    target: str
    base: str
    policy: str
    marker: str
    actor: int

    def __post_init__(self):
        for branch in (self.branch, self.target):
            RefIdentity("refs/heads/" + branch)
        check(
            self.branch != self.target
            and all((self.attempt, self.role, self.incarnation, self.marker))
        )
        check(all(positive(i) for i in (self.number, self.pull_id, self.actor)))
        check(
            all(
                re.fullmatch("[a-f0-9]{40}", s)
                for s in (self.head, self.source_tree, self.base)
            )
        )
        check(re.fullmatch("[a-f0-9]{64}", self.policy))


@dataclass(frozen=True)
class Check:
    workflow: int
    run: int
    job: int
    attempt: int
    app: int
    name: str
    path: str
    workflow_sha256: str
    merge: str
    tree: str

    def __post_init__(self):
        check(
            all(
                positive(i)
                for i in (self.workflow, self.run, self.job, self.attempt, self.app)
            )
        )
        check(re.fullmatch(r"\.github/workflows/[a-zA-Z0-9_-]+\.ya?ml", self.path))
        check(all(re.fullmatch("[0-9a-f]{40}", s) for s in (self.merge, self.tree)))
        check(self.name and re.fullmatch("[0-9a-f]{64}", self.workflow_sha256))


def _coordinates(row, b, repo):
    check((row["id"], row["number"]) == (b.pull_id, b.number))
    for key, branch, sha in [("head", b.branch, b.head), ("base", b.target, b.base)]:
        side = row[key]
        check((side["repo"]["id"], side["ref"], side["sha"]) == (repo, branch, sha))


def _tip(host, branch):
    ref = host.read("git/ref/heads/" + quote(branch, safe=""))
    check(ref["ref"] == "refs/heads/" + branch and ref["object"]["type"] == "commit")
    return ref["object"]["sha"]


def _commit(host, sha, tree, parents=None):
    row = host.read("git/commits/" + sha)
    check(row["sha"] == sha and row["tree"]["sha"] == tree)
    if parents is not None:
        check([p["sha"] for p in row["parents"]] == parents)


def _pull(host, b):
    repo = host.repository()
    check(repo["default_branch"] == b.target, "wrong-default")
    owner = repo["full_name"].split("/")[0]
    heads = quote(owner + ":" + b.branch, safe="")
    pulls = host.read(
        f"pulls?state=all&head={heads}&base={quote(b.target, safe='')}&per_page=100"
    )
    check(len(pulls) == 1)
    _coordinates(pulls[0], b, repo["id"])
    pr = host.read(f"pulls/{b.number}")
    _coordinates(pr, b, repo["id"])
    check(pr["body"] == b.marker and pr["user"]["id"] == b.actor == host.scope.actor_id)
    return pr


def _successful(row, head):
    check(row["head_sha"] == head)
    check(
        row["status"]
        not in ("in_progress", "queued", "pending", "waiting", "requested"),
        "check-pending",
    )
    check(
        row["head_sha"] == head
        and row["status"] == "completed"
        and row["conclusion"] == "success",
        "check-not-successful",
    )


def _workflow(host, b, ci, log, prior):
    repo = host.scope.repository_id
    latest = host.read(
        f"actions/workflows/{ci.workflow}/runs?event=pull_request&head_sha={b.head}&per_page=100"
    )
    check(latest["total_count"] != 0, "check-pending")
    check(
        latest["total_count"] == len(latest["workflow_runs"]) == 1
        and latest["workflow_runs"][0]["id"] == ci.run
    )
    run = host.read(f"actions/runs/{ci.run}")
    _successful(run, b.head)
    check(
        (
            run["repository"]["id"],
            run["id"],
            run["run_attempt"],
            run["workflow_id"],
            run["path"],
            run["event"],
        )
        == (repo, ci.run, ci.attempt, ci.workflow, ci.path, "pull_request")
    )
    # GitHub can drop the run association once the PR is merged.
    if run["pull_requests"] == []:
        check(prior)
    else:
        check(len(run["pull_requests"]) == 1)
        _coordinates(run["pull_requests"][0], b, repo)
    job = host.read(f"actions/jobs/{ci.job}")
    _successful(job, b.head)
    check(
        (job["id"], job["name"], job["run_id"], job["run_attempt"])
        == (ci.job, ci.name, ci.run, ci.attempt)
    )
    path = f"check-runs/{ci.job}"
    check(
        job["check_run_url"]
        == f"https://api.github.com/repos/{host.scope.repository}/{path}"
    )
    result = host.read(path)
    _successful(result, b.head)
    check(
        (result["id"], result["name"], result["app"]["id"]) == (ci.job, ci.name, ci.app)
    )
    workflow = host.read(f"contents/{ci.path}?ref={ci.merge}")
    check(
        workflow["encoding"] == "base64"
        and sha256(
            b64decode(workflow["content"].replace("\n", ""), validate=True)
        ).hexdigest()
        == ci.workflow_sha256
    )
    _commit(host, b.head, b.source_tree)
    _commit(host, ci.merge, ci.tree, [b.base, b.head])
    line = log(ci.run, ci.attempt, ci.job)
    check(
        line
        == f"TESTED {repo} {ci.run} {ci.attempt} {ci.merge} {ci.tree} {b.base} {b.head}"
    )


class Evidence:
    binding = None

    def bind(
        self, binding: Binding, ci: Check, log, *, prior: ReviewResult | None = None
    ):
        """Trusted host supplies pinned coordinates and authenticated job log reader."""
        self.prior = prior
        self.binding, self.ci, self.log = binding, ci, log

    def draft(self):
        b = self.binding
        check(b is not None)
        pr = _pull(self.host, b)
        check(pr["state"] == "open" and pr["draft"] is True and not pr["merged"])
        return b

    def observe_review(self, request):
        return self._observe(request, False)

    def observe_delivery(self, request):
        return self._observe(request, True)

    def _observe(self, request, landed):
        result = DeliveryResult if landed else ReviewResult
        b = self.binding
        if not b:
            return result(
                request=request, status="unsupported", evidence=("no-binding",)
            )
        try:
            check(
                (
                    request.attempt,
                    request.source.commit,
                    request.source.tree,
                    request.target.repository,
                    request.target.ref.name,
                    request.target_commit,
                    request.policy_digest,
                )
                == (
                    b.attempt,
                    b.head,
                    b.source_tree,
                    self.host.scope.repository,
                    "refs/heads/" + b.target,
                    b.base,
                    b.policy,
                )
            )
            pr = _pull(self.host, b)
            sha = pr["merge_commit_sha"]
            if landed:
                check(
                    pr["state"] == "closed"
                    and pr["merged"] is True
                    and not pr["draft"]
                    and re.fullmatch("[0-9a-f]{40}", sha)
                )
                _commit(self.host, sha, self.ci.tree, [b.base, b.head])
            else:
                check(
                    pr["state"] == "open" and not pr["merged"] and sha == self.ci.merge
                )
            prior = self.prior
            matched = (
                landed
                and isinstance(prior, ReviewResult)
                and prior.status == "verified"
                and prior.request.model_dump() == request.model_dump()
                and prior.evidence
                == (digest(asdict(b)), digest(asdict(self.ci)), self.ci.merge)
            )
            _workflow(self.host, b, self.ci, self.log, matched)
            check(
                _tip(self.host, b.branch) == b.head
                and _tip(self.host, b.target) == (sha if landed else b.base)
            )
            return result(
                request=request,
                status="verified",
                evidence=(digest(asdict(b)), digest(asdict(self.ci)), sha),
            )
        except Unavailable as error:
            return result(
                request=request,
                status="pending"
                if error.reason
                in ("unavailable", "throttled", "check-pending", "missing")
                else "rejected",
                evidence=(error.reason, str(error.delay or "hold")),
            )
        except (KeyError, TypeError, ValueError, IndexError, OSError):
            return result(
                request=request, status="rejected", evidence=("invalid-host-evidence",)
            )
