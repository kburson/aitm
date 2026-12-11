import base64
import gzip
import json
import sys
from contextlib import nullcontext
from hashlib import sha1, sha256
from io import BytesIO
from os import linesep
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, call
from zipfile import ZipFile, ZipInfo

import ci_recovery as recovery
import pytest
import verify_pr as verifier_module
from github_transport import GhTransport, GitHubTransportError, ProcessOutput
from path_map import GitTreeEntry
from verify_pr import (
    VERIFIER,
    EvidenceGitHub,
    Hold,
    checked_out_base,
    complete_pages,
    live_pull,
    main,
    read_attempt,
    read_evidence_archive,
    verify_pr,
)

FIXTURES = Path(__file__).parent / "fixtures" / "verify-pr"
REPO = "kburson/aitm"
REPO_ID = 1450406435
PR = 108
TARGET = "ci-proof/103-integration"
BASE = "afbaf6e93ab1ad57a312b06a75b0d09029b9409a"
HEAD = "f780f875986e95bd654c0553c574c336f728a4fa"
MERGE = "0ab2aebd8e4ab78d93a1f010f84c5e811d714733"
RUN = 42821747864
SUITE = 115969504499
RUN_LIST = (
    f"actions/workflows/412848571/runs?head_sha={HEAD}&event=pull_request&per_page=100"
)
ATTEMPT = f"actions/runs/{RUN}/attempts/1"
JOBS = f"{ATTEMPT}/jobs?per_page=100"
ARTIFACTS = f"actions/runs/{RUN}/artifacts?per_page=100"
ARCHIVE = "actions/artifacts/13766658345/zip"
WORKFLOW = "actions/workflows/ci.yml"


class FixtureGitHub(EvidenceGitHub):
    def __init__(self, *, verified):
        super().__init__(REPO)
        self.documents = json.loads(
            gzip.decompress((FIXTURES / "proof-api.json.gz").read_bytes())
        )
        self.raw_archive = (FIXTURES / "proof-archive.zip").read_bytes()
        self.verified = verified

    def document(self, endpoint):
        if endpoint not in self.documents:
            raise Hold(f"missing fixture API {endpoint}")
        return json.loads(json.dumps(self.documents[endpoint]))

    def _pages(self, endpoint, key, repository_id):
        assert repository_id == REPO_ID
        return complete_pages(self.document(endpoint), key)

    def artifact_archive(self, artifact, limit):
        assert f"actions/artifacts/{artifact}/zip" == ARCHIVE
        assert len(self.raw_archive) <= limit
        return self.raw_archive

    def verify(self, subject, bundle, claim):
        return self.verified

    def check(self, *, checkout=BASE, reviewed_tree=None):
        return verify_pr(
            self, PR, TARGET, checkout, reviewed_tree=reviewed_tree, attestor=self
        )


def rewritten_archive(entries):
    buf = BytesIO()
    with ZipFile(buf, "w") as archive:
        for name, data in entries:
            archive.writestr(name, data)
    return buf.getvalue()


def with_archive(client, raw):
    client.raw_archive = raw
    artifact = next(
        item
        for item in client.documents[ARTIFACTS][0]["artifacts"]
        if item["name"] == "aitm-ci-evidence-a1"
    )
    artifact.update(size_in_bytes=len(raw), digest="sha256:" + sha256(raw).hexdigest())


def replace_policy(client, transform):
    base_commit = client.documents[f"git/commits/{BASE}"]
    base_tree = client.documents[f"git/trees/{base_commit['tree']['sha']}?recursive=1"]
    base_entry = next(
        x for x in base_tree["tree"] if x["path"] == "tools/ci/policy.json"
    )
    raw = client.documents[f"git/blobs/{base_entry['sha']}"]
    import base64

    policy = json.loads(base64.b64decode(raw["content"]))
    transform(policy)
    contents = json.dumps(policy).encode()
    object_id = sha1(f"blob {len(contents)}\0".encode() + contents).hexdigest()
    client.documents[f"git/blobs/{object_id}"] = {
        "encoding": "base64",
        "sha": object_id,
        "size": len(contents),
        "content": base64.b64encode(contents).decode(),
    }
    commit = client.documents[f"git/commits/{MERGE}"]
    tree = client.documents[f"git/trees/{commit['tree']['sha']}?recursive=1"]
    candidate_entry = next(
        x for x in tree["tree"] if x["path"] == "tools/ci/policy.json"
    )
    candidate_entry["sha"] = object_id
    return tree["sha"], object_id


@pytest.fixture
def client(verified_signature):
    return FixtureGitHub(verified=verified_signature)


@pytest.fixture(scope="module")
def verified_signature():
    return json.loads((FIXTURES / "verified-claims.json").read_bytes())


@pytest.fixture
def attempt_records(client):
    selected = client.documents[RUN_LIST][0]["workflow_runs"][0]
    selected["created_at"] = "2026-11-11T16:25:48Z"
    record = client.documents[ATTEMPT]
    record["run_started_at"] = "2026-11-11T16:42:28Z"
    record["updated_at"] = "2026-11-11T16:50:34Z"
    return selected, record


@pytest.mark.parametrize("created_at", ["2026-11-11T16:25:48Z", "2026-11-11T16:42:30Z"])
def test_rerun_accepts_original_or_attempt_creation_time(
    client, attempt_records, created_at
):
    selected, record = attempt_records
    selected["run_attempt"] = record["run_attempt"] = 3
    record["created_at"] = created_at
    attempt_path = f"actions/runs/{RUN}/attempts/3"
    client.documents[attempt_path] = client.documents.pop(ATTEMPT)
    pull = live_pull(client, PR, TARGET)

    path, started, suite = read_attempt(client, pull, selected["workflow_id"], selected)

    assert path == attempt_path
    assert started.isoformat() == "2026-11-11T16:42:28+00:00"
    assert suite["id"] == SUITE


@pytest.mark.parametrize(
    ("attempt", "created_at", "reason"),
    [
        (1, "2026-11-11T16:42:30Z", "first attempt creation disagrees"),
        (3, "2026-11-11T16:25:47Z", "rerun creation falls outside"),
        (3, "2026-11-11T16:50:35Z", "rerun creation falls outside"),
    ],
)
def test_attempt_rejects_inconsistent_creation_time(
    client, attempt_records, attempt, created_at, reason
):
    selected, record = attempt_records
    selected["run_attempt"] = record["run_attempt"] = attempt
    record["created_at"] = created_at
    client.documents[f"actions/runs/{RUN}/attempts/{attempt}"] = record
    pull = live_pull(client, PR, TARGET)

    with pytest.raises(Hold, match=reason):
        read_attempt(client, pull, selected["workflow_id"], selected)


def test_rerun_start_cannot_predate_original_run(client, attempt_records):
    selected, record = attempt_records
    selected["run_attempt"] = record["run_attempt"] = 3
    record["created_at"] = "2026-11-11T16:42:30Z"
    record["run_started_at"] = "2026-11-11T16:25:47Z"
    client.documents[f"actions/runs/{RUN}/attempts/3"] = record
    pull = live_pull(client, PR, TARGET)

    with pytest.raises(Hold, match="attempt start predates run"):
        read_attempt(client, pull, selected["workflow_id"], selected)


def test_canonical_proof_projects_the_verified_evidence(client):
    result = client.check()
    assert result["run_id"] == RUN
    assert result["run_attempt"] == 1
    assert result["head"] == HEAD
    assert result["base"] == BASE
    assert result["tested"] == MERGE
    assert result["coverage"]["product"]["covered_lines"] > 0
    assert result["artifact_id"] == 13766658345
    assert result["verified_at"].endswith("+00:00")


def test_pinned_gh_verifies_offline_bundle_and_refuses_a_different_subject():
    with ZipFile(FIXTURES / "bootstrap-archive.zip") as archive:
        subject = archive.read("candidate.json")
        bundle = archive.read("attestation.sigstore.json")
    claim = verifier_module.AttestationClaim(
        repository=REPO,
        workflow=".github/workflows/ci.yml",
        issuer="https://token.actions.githubusercontent.com",
        predicate="https://slsa.dev/provenance/v1",
        ref="refs/pull/107/merge",
        digest="96ab651324a28198d58b8c75c8448d07763fa2a9",
    )
    adapter = verifier_module.GhAttestation(
        trusted_root=FIXTURES / "public-trusted-root.jsonl",
    )
    result = adapter.verify(subject, bundle, claim)
    [verified] = result
    certificate = verified["verificationResult"]["signature"]["certificate"]
    assert certificate["runInvocationURI"] == (
        f"https://github.com/{REPO}/actions/runs/42819951099/attempts/1"
    )
    assert certificate["sourceRepositoryIdentifier"] == str(REPO_ID)
    assert certificate["sourceRepositoryDigest"] == claim.digest

    with pytest.raises(
        Hold, match="signature verification failed with pinned GitHub CLI"
    ):
        adapter.verify(subject + b" ", bundle, claim)


@pytest.fixture
def pinned_gh_executable(tmp_path, monkeypatch):
    selected = tmp_path / "gh"
    selected.touch(mode=0o700)
    monkeypatch.setenv("PATH", str(tmp_path))
    return selected


def test_pinned_gh_uses_the_same_absolute_executable_after_path_changes(
    pinned_gh_executable, monkeypatch, tmp_path
):
    other = tmp_path / "other"
    other.mkdir()
    (other / "gh").touch(mode=0o700)
    launched = []

    def run(argv, *, body, credentials, timeout, limit):
        launched.append(argv)
        if argv[-1] == "--version":
            monkeypatch.setenv("PATH", str(other))
            return ProcessOutput(0, f"gh version {verifier_module.GH_VERSION}".encode())
        return ProcessOutput(0, b"[]")

    monkeypatch.setattr(verifier_module, "run_github_cli", run)
    claim = verifier_module.AttestationClaim(
        REPO,
        ".github/workflows/ci.yml",
        verifier_module.ISSUER,
        verifier_module.PREDICATE,
        "refs/pull/108/merge",
        MERGE,
    )
    assert verifier_module.GhAttestation().verify(b"subject", b"bundle", claim) == []
    pinned = str(pinned_gh_executable.resolve())
    assert launched[0] == (pinned, "--version")
    assert launched[1][:3] == (pinned, "attestation", "verify")
    assert len(launched) == 2


@pytest.mark.parametrize(
    ("failure", "reason"),
    [
        ("timeout", "trusted command timed out"),
        ("byte-limit", "trusted command output exceeds limit"),
        ("command", "trusted command could not complete"),
        ("missing", "trusted command could not complete"),
        ("exit", "trusted command failed"),
        ("version", "use pinned GitHub CLI"),
    ],
)
def test_pinned_gh_refuses_launch_or_version_failure(
    monkeypatch, pinned_gh_executable, failure, reason
):
    def fail(argv, *, body, credentials, timeout, limit):
        assert argv == (str(pinned_gh_executable.resolve()), "--version")
        assert (body, timeout, limit) == (None, 90, 4096)
        assert credentials is verifier_module.os.environ
        if failure == "exit":
            return ProcessOutput(1, b"")
        if failure == "version":
            return ProcessOutput(0, b"gh version 2.96.0")
        raise GitHubTransportError(failure, "fixture failure")

    monkeypatch.setattr(verifier_module, "run_github_cli", fail)
    if failure == "missing":
        pinned_gh_executable.unlink()
    claim = verifier_module.AttestationClaim(
        REPO,
        ".github/workflows/ci.yml",
        verifier_module.ISSUER,
        verifier_module.PREDICATE,
        "refs/pull/108/merge",
        MERGE,
    )
    with pytest.raises(Hold, match=reason):
        verifier_module.GhAttestation().verify(b"subject", b"bundle", claim)


@pytest.mark.parametrize(
    ("endpoint", "path", "value", "reason"),
    [
        ("", ("visibility",), "private", "public"),
        ("pulls/108", ("number",), 109, "PR identity"),
        ("pulls/108", ("head", "repo", "id"), 999, "same-repository"),
        ("pulls/108", ("base", "ref"), "trunk", "target"),
        ("pulls/108", ("head", "sha"), "f" * 40, "fixture API"),
        (f"git/ref/heads/{TARGET}", ("object", "sha"), "f" * 40, "target"),
        ("git/ref/pull/108/merge", ("object", "sha"), "f" * 40, "merge ref"),
        (WORKFLOW, ("path",), ".github/workflows/lookalike.yml", "canonical workflow"),
        (RUN_LIST, (0, "workflow_runs", 0, "pull_requests"), [], "association"),
        (RUN_LIST, (0, "workflow_runs", 0, "workflow_id"), 999, "canonical run"),
        (RUN_LIST, (0, "workflow_runs", 0, "repository", "id"), 999, "canonical run"),
        (ATTEMPT, ("run_attempt",), 2, "selected attempt"),
        (ATTEMPT, ("status",), "in_progress", "selected attempt"),
        (f"check-suites/{SUITE}", ("app", "slug"), "lookalike", "check suite"),
        (
            f"git/commits/{MERGE}",
            ("parents",),
            [{"sha": HEAD}, {"sha": BASE}],
            "ordered",
        ),
        (JOBS, (0, "jobs", 0, "conclusion"), "skipped", "required job"),
        (JOBS, (0, "jobs", 0, "conclusion"), "cancelled", "required job"),
        (JOBS, (0, "jobs", 0, "run_attempt"), 2, "required job"),
        (JOBS, (0, "jobs", 0, "started_at"), "2020-01-01T00:00:00Z", "required job"),
        (JOBS, (0, "jobs", 0, "name"), "unknown-job", "required job"),
        (
            ARTIFACTS,
            (0, "artifacts", 0, "name"),
            "aitm-ci-unexpected-a1",
            "artifact name",
        ),
        (ARTIFACTS, (0, "artifacts", 2, "expired"), True, "artifact custody"),
        (ARTIFACTS, (0, "artifacts", 2, "workflow_run", "id"), 999, "artifact custody"),
        (ARTIFACTS, (0, "artifacts", 2, "digest"), "sha256:" + "1" * 64, "archive"),
    ],
)
def test_fails_closed_on_one_bad_provider_field(client, endpoint, path, value, reason):
    data = client.documents[endpoint]
    for key in path[:-1]:
        data = data[key]
    data[path[-1]] = value
    with pytest.raises(Hold, match=reason):
        client.check()


@pytest.mark.parametrize("operation", ["remove", "duplicate"])
def test_missing_or_duplicate_required_attempt_jobs(client, operation):
    page = client.documents[JOBS][0]
    if operation == "remove":
        page["jobs"].pop()
        page["total_count"] -= 1
    else:
        page["jobs"].append(page["jobs"][0].copy())
        page["total_count"] += 1
    with pytest.raises(Hold, match="job"):
        client.check()


@pytest.mark.parametrize("operation", ["remove", "duplicate"])
def test_missing_or_duplicate_final_attempt_artifact(client, operation):
    page = client.documents[ARTIFACTS][0]
    final = next(
        item for item in page["artifacts"] if item["name"] == "aitm-ci-evidence-a1"
    )
    if operation == "remove":
        page["artifacts"].remove(final)
        page["total_count"] -= 1
    else:
        page["artifacts"].append(dict(final, id=final["id"] + 1))
        page["total_count"] += 1
    with pytest.raises(
        Hold, match="selected attempt artifact|duplicate attempt artifact"
    ):
        client.check()


def test_incomplete_pagination_refuses_ambiguous_inventory(client):
    client.documents[RUN_LIST][0]["total_count"] += 1
    with pytest.raises(Hold, match="incomplete"):
        client.check()


def test_newer_pending_run_cannot_fall_back_to_signed_pass(client):
    page = client.documents[RUN_LIST][0]
    newer = dict(page["workflow_runs"][0], id=RUN + 1, status="queued", conclusion=None)
    page["workflow_runs"].append(newer)
    page["total_count"] += 1
    with pytest.raises(Hold, match="selected attempt"):
        client.check()


def test_older_run_in_second_page_does_not_replace_current(client):
    page = client.documents[RUN_LIST][0]
    older = dict(
        page["workflow_runs"][0], id=RUN - 1, created_at="2026-01-01T00:00:00Z"
    )
    page["total_count"] = 2
    client.documents[RUN_LIST].append({"total_count": 2, "workflow_runs": [older]})
    assert client.check()["run_id"] == RUN


def test_unchanged_candidate_recheck_detects_movement(client, verified_signature):
    read = client.pull_request
    signed = False

    def move_on_second_read(number):
        if number == PR and signed:
            client.documents[f"pulls/{number}"]["merge_commit_sha"] = "f" * 40
        return read(number)

    def verify_then_move(subject, bundle, claim):
        nonlocal signed
        signed = True
        return verified_signature

    client.pull_request = move_on_second_read
    client.verify = verify_then_move
    with pytest.raises(Hold, match="merge ref"):
        client.check()


@pytest.mark.parametrize(
    "moved_ref",
    [None, "target", "merge"],
    ids=["unchanged", "target-moved", "merge-moved"],
)
def test_final_verifier_reads_use_typed_rest_routes(client, moved_ref):
    routes = []
    target_ref = f"git/ref/heads/{TARGET}"
    merge_ref = f"git/ref/pull/{PR}/merge"
    ref_routes = {"target": target_ref, "merge": merge_ref}
    subject, bundle = read_evidence_archive(client.raw_archive)

    def runner(argv, *, body, **_options):
        assert argv[:-1] == (
            "/fixture/gh",
            "api",
            "--hostname",
            "github.com",
            "--include",
            "--method",
            "GET",
            "--",
        )
        assert body is None
        prefix = f"repos/{REPO}"
        assert argv[-1] == prefix or argv[-1].startswith(prefix + "/")
        route = argv[-1].removeprefix(prefix).removeprefix("/")
        routes.append(route)
        if route == ARCHIVE:
            payload = client.raw_archive
        else:
            document = client.document(route)
            if route == ref_routes.get(moved_ref) and routes.count(route) == 2:
                document["object"]["sha"] = "f" * 40
            if isinstance(document, list):
                [document] = document
            payload = json.dumps(document).encode()
        return ProcessOutput(0, b"HTTP/2 200\r\n\r\n" + payload)

    github = EvidenceGitHub(
        REPO,
        transport=GhTransport("/fixture/gh", REPO, "fixture-token", runner=runner),
    )
    methods = (
        "repository",
        "git_ref",
        "ci_workflow",
        "git_commit",
        "git_tree_entries",
        "git_blob",
    )
    for name in methods:
        setattr(github, name, Mock(wraps=getattr(github, name)))

    def attest(actual_subject, actual_bundle, claim):
        assert (actual_subject, actual_bundle) == (subject, bundle)
        assert (claim.ref, claim.digest) == (f"refs/pull/{PR}/merge", MERGE)
        return client.verified

    attestor = SimpleNamespace(verify=attest)
    if moved_ref is None:
        proof = verify_pr(github, PR, TARGET, BASE, attestor=attestor)
        assert (proof["base"], proof["head"], proof["tested"]) == (BASE, HEAD, MERGE)
    else:
        context = {"target": "target", "merge": "merge ref"}[moved_ref]
        with pytest.raises(Hold, match=f"live {context} moved"):
            verify_pr(github, PR, TARGET, BASE, attestor=attestor)

    prefix = ["", f"pulls/{PR}", target_ref, merge_ref]
    assert routes[:5] == [*prefix, WORKFLOW]
    after_attestation = {
        None: [*prefix, WORKFLOW, RUN_LIST],
        "target": prefix[:3],
        "merge": prefix,
    }
    assert routes[routes.index(ARCHIVE) + 1 :] == after_attestation[moved_ref]
    assert github.repository.call_count == 2
    assert github.git_ref.call_args_list == [
        call(f"refs/heads/{TARGET}"),
        call(f"refs/pull/{PR}/merge"),
        call(f"refs/heads/{TARGET}"),
        *([] if moved_ref == "target" else [call(f"refs/pull/{PR}/merge")]),
    ]
    assert github.ci_workflow.call_count == (2 if moved_ref is None else 1)
    assert github.git_commit.call_args_list == [call(MERGE), call(BASE)]
    assert github.git_tree_entries.call_args_list == [
        call(client.documents[f"git/commits/{sha}"]["tree"]["sha"])
        for sha in (BASE, MERGE)
    ]
    assert {item.args[0] for item in github.git_blob.call_args_list} == {
        route.removeprefix("git/blobs/")
        for route in client.documents
        if route.startswith("git/blobs/")
    }


@pytest.mark.parametrize(
    "claim",
    [
        "issuer",
        "sourceRepositoryIdentifier",
        "buildSignerURI",
        "buildSignerDigest",
        "buildConfigURI",
        "buildConfigDigest",
        "buildTrigger",
        "sourceRepositoryRef",
        "sourceRepositoryDigest",
        "runInvocationURI",
        "sourceRepositoryURI",
        "runnerEnvironment",
        "sourceRepositoryVisibilityAtSigning",
    ],
)
def test_wrong_cryptographically_verified_claim_holds(
    client, verified_signature, claim
):
    # Model the independently verified certificate boundary one claim at a time.
    client.verified = json.loads(json.dumps(verified_signature))
    cert = client.verified[0]["verificationResult"]["signature"]["certificate"]
    cert[claim] = "wrong"
    with pytest.raises(Hold, match=claim):
        client.check()


def override_signed_report(client, verified_signature, transform):
    # Exercise post-verification report policy with a test-only verified output.
    subject, bundle = read_evidence_archive(client.raw_archive)
    report = json.loads(subject)
    transform(report)
    subject = json.dumps(report).encode()
    with_archive(
        client,
        rewritten_archive(
            [
                ("candidate.json", subject),
                ("attestation.sigstore.json", bundle),
            ]
        ),
    )
    client.verified = json.loads(json.dumps(verified_signature))
    statement = client.verified[0]["verificationResult"]["statement"]
    statement["subject"][0]["digest"]["sha256"] = sha256(subject).hexdigest()


@pytest.mark.parametrize(
    ("path", "value", "reason"),
    [
        (("schema",), "aitm.ci-candidate/v1", "schema"),
        (("head",), "f" * 40, "candidate head"),
        (("base",), "f" * 40, "candidate base"),
        (("tested",), "f" * 40, "candidate tested"),
        (("tree",), "f" * 40, "candidate tree"),
        (("run",), RUN + 1, "candidate run"),
        (("attempt",), 2, "candidate attempt"),
        (("pr",), 107, "candidate pr"),
        (("controls", "workflow"), "f" * 40, "control"),
        (("checkouts", "python"), "f" * 40, "checkout"),
        (("jobs", "python"), "skipped", "lane"),
        (("result", "passed"), False, "Python evidence"),
        (
            ("result", "coverage", "product"),
            {"covered_lines": 179, "num_statements": 200},
            "product coverage",
        ),
        (
            ("result", "coverage", "helpers"),
            {"covered_lines": 179, "num_statements": 200},
            "helpers coverage",
        ),
        (("base_identity", "observer"), "f" * 64, "trusted base"),
        (("children", 0, "covered_lines"), 0, "child"),
        (("platform", "filesystem"), "other", "Darwin"),
        (("wheel",), "invalid", "wheel"),
        (("platform",), None, "platform evidence"),
    ],
)
def test_signed_payload_claims_do_not_override_trusted_evidence(
    client, verified_signature, path, value, reason
):
    def mutate(report):
        branch = report
        for key in path[:-1]:
            branch = branch[key]
        branch[path[-1]] = value

    override_signed_report(client, verified_signature, mutate)
    with pytest.raises(Hold, match=reason):
        client.check()


@pytest.mark.parametrize(
    ("change", "passes"),
    [
        ({}, True),
        ({"runtime": "3.13.8"}, False),
        ({"image": ""}, False),
        ({"image": "ubuntu24:other"}, False),
        ({"filesystem": "apfs"}, False),
    ],
)
def test_ubuntu_evidence_matches_the_pinned_runtime_and_runner(
    client, verified_signature, change, passes
):
    def mutate(report):
        image = "ubuntu24:20261118.1"
        report["base_identity"]["image"] = image
        report["platform"] = {
            "os": "Linux",
            "image": image,
            "runtime": "3.13.9",
            **change,
        }

    override_signed_report(client, verified_signature, mutate)
    if passes:
        assert client.check()["run_id"] == RUN
    else:
        with pytest.raises(Hold, match="platform evidence"):
            client.check()

    for release in ("24", "26"):
        runner = f"ubuntu-{release}.04"
        for job in client.documents[JOBS][0]["jobs"]:
            if job["name"] in {"python", "python-base"}:
                job["labels"] = [runner]

        def mixed(report):
            report["schema"] = "aitm.ci-candidate/v3"
            report["base_identity"].update(
                runner=runner, image=f"ubuntu{release}:20261116.376.1"
            )
            report["platform"] = {
                "os": "Linux",
                "runtime": "3.13.9",
                "runner": runner,
                "image": f"ubuntu{release}:20261116.133.1",
                **change,
            }

        override_signed_report(client, verified_signature, mixed)
        if passes or change == {"image": "ubuntu24:other"} and release == "24":
            assert client.check()["run_id"] == RUN
        else:
            with pytest.raises(Hold, match="platform evidence"):
                client.check()

        if passes:
            base_job = next(
                job
                for job in client.documents[JOBS][0]["jobs"]
                if job["name"] == "python-base"
            )
            base_job["labels"] = ["ubuntu-22.04"]
            with pytest.raises(Hold, match="authenticated runner labels"):
                client.check()

            base_job["labels"] = [runner]

            def missing(report):
                mixed(report)
                del report["base_identity"]["runner"]

            override_signed_report(client, verified_signature, missing)
            with pytest.raises(Hold, match="platform evidence"):
                client.check()


def test_both_unrounded_coverage_floors_accept_exactly_ninety(
    client, verified_signature
):
    def mutate(report):
        report["result"]["coverage"] = {
            "product": {"covered_lines": 9000, "num_statements": 10000},
            "helpers": {"covered_lines": 9, "num_statements": 10},
        }

    override_signed_report(client, verified_signature, mutate)
    assert client.check()["coverage"]["helpers"]["covered_lines"] == 9


def _path_selection(report, mode, tests):
    labels = [item["label"] for item in report["children"]]
    return {
        "schema": "aitm.path-selection/v1",
        "mode": mode,
        "tests": tests,
        "key": "full" if mode == "full" else "cd" * 32,
        "source": "base",
        "children": {label: f"unselected/{label}.py" for label in labels},
    }


def test_mapped_selection_does_not_apply_the_product_floor(client, verified_signature):
    def mutate(report):
        report["selection"] = _path_selection(
            report, "mapped", ["packages/aitm-usage/tests/test_grok.py"]
        )
        report["result"]["baseline_tests"] = 0
        report["result"]["coverage"]["product"] = {
            "covered_lines": 1,
            "num_statements": 100,
        }
        report["children"] = []

    override_signed_report(client, verified_signature, mutate)
    assert client.check()["coverage"]["product"]["covered_lines"] == 1


def test_checks_selection_accepts_no_product_tests(client, verified_signature):
    def mutate(report):
        report["selection"] = _path_selection(report, "checks", [])
        report["result"]["tests"] = 0
        report["result"]["baseline_tests"] = 0
        report["result"]["coverage"]["product"] = {
            "covered_lines": 0,
            "num_statements": 0,
        }
        report["children"] = []

    override_signed_report(client, verified_signature, mutate)
    assert client.check()["coverage"]["product"]["num_statements"] == 0


def test_full_selection_keeps_the_product_floor(client, verified_signature):
    def mutate(report):
        report["selection"] = _path_selection(report, "full", [])
        report["result"]["coverage"]["product"] = {
            "covered_lines": 1,
            "num_statements": 100,
        }

    override_signed_report(client, verified_signature, mutate)
    with pytest.raises(Hold, match="product coverage"):
        client.check()


def test_malformed_path_selection_holds(client, verified_signature):
    def mutate(report):
        report["selection"] = {"schema": "aitm.path-selection/v1", "mode": "mapped"}

    override_signed_report(client, verified_signature, mutate)
    with pytest.raises(Hold, match="path selection"):
        client.check()


def test_gate_controls_require_matching_reviewed_tree_and_keep_existing_jobs(client):
    tree, _ = replace_policy(client, lambda p: p["pr_jobs"].remove("quality"))
    with pytest.raises(Hold, match="reviewed tree"):
        client.check()
    with pytest.raises(Hold, match="weakens.*pr_jobs"):
        client.check(reviewed_tree=tree)


@pytest.mark.parametrize(
    "path",
    [
        "packages/aitm-usage/conftest.py",
        "tools/conftest.py",
        "packages/aitm-usage/.coveragerc",
        "packages/aitm-usage/sitecustomize.py",
    ],
)
def test_active_ci_hook_additions_require_review(client, path):
    commit = client.documents[f"git/commits/{MERGE}"]
    tree = client.documents[f"git/trees/{commit['tree']['sha']}?recursive=1"]
    tree["tree"].append(
        {"path": path, "mode": "100644", "type": "blob", "sha": "1" * 40}
    )
    with pytest.raises(Hold, match="reviewed tree"):
        client.check()


def test_reviewed_additive_policy_requires_the_new_job(client):
    tree, _ = replace_policy(client, lambda p: p["pr_jobs"].append("file-quality"))
    with pytest.raises(Hold, match="required job"):
        client.check(reviewed_tree=tree)


def test_reviewed_candidate_binds_added_verifier_blob(client, verified_signature):
    tree_id, policy_id = replace_policy(client, lambda p: p["helpers"].append(VERIFIER))
    tree = client.documents[f"git/trees/{tree_id}?recursive=1"]
    verifier_id = "7" * 40
    tree["tree"].append(
        {"path": VERIFIER, "mode": "100644", "type": "blob", "sha": verifier_id}
    )

    def add_signed_controls(report):
        report["controls"].update(policy=policy_id, verifier=verifier_id)

    with pytest.raises(Hold, match="control blobs"):
        client.check(reviewed_tree=tree_id)
    override_signed_report(client, verified_signature, add_signed_controls)
    assert client.check(reviewed_tree=tree_id)["controls"]["verifier"] == verifier_id


def test_archive_forwards_exact_subject_and_bundle_and_propagates_verifier_hold(client):
    subject, bundle = read_evidence_archive(client.raw_archive)
    changed = subject + b" "
    with_archive(
        client,
        rewritten_archive(
            [
                ("candidate.json", changed),
                ("attestation.sigstore.json", bundle),
            ]
        ),
    )

    def reject(received_subject, received_bundle, claim):
        assert received_subject == changed
        assert received_bundle == bundle
        assert claim == verifier_module.AttestationClaim(
            repository=REPO,
            workflow=".github/workflows/ci.yml",
            issuer="https://token.actions.githubusercontent.com",
            predicate="https://slsa.dev/provenance/v1",
            ref="refs/pull/108/merge",
            digest=MERGE,
        )
        raise Hold("fixture rejected signature")

    client.verify = reject
    with pytest.raises(Hold, match="fixture rejected signature"):
        client.check()


@pytest.mark.parametrize(
    "name",
    [
        "../candidate.json",
        "unexpected.json",
        "candidate.json/",
        "candidate.json\x00suffix",
    ],
)
def test_archive_rejects_nonexact_member_names(name):
    raw = rewritten_archive([(name, b"{}"), ("attestation.sigstore.json", b"{}")])
    if "\x00" in name:
        # zipfile normalizes names on write. Mutate both filename records without
        # changing their declared byte lengths to reproduce the raw NUL form.
        raw = rewritten_archive(
            [("candidate.jsonZsuffix", b"{}"), ("attestation.sigstore.json", b"{}")]
        ).replace(b"candidate.jsonZsuffix", b"candidate.json\x00suffix")
    with pytest.raises(Hold, match="archive member"):
        read_evidence_archive(raw)


def test_archive_rejects_symlink_and_overlarge_members():
    link = ZipInfo("candidate.json")
    link.create_system = 3
    link.external_attr = 0o120777 << 16
    for member in [(link, b"target"), ("candidate.json", b"x" * (2**20 + 1))]:
        raw = rewritten_archive([member, ("attestation.sigstore.json", b"{}")])
        with pytest.raises(Hold, match="archive member"):
            read_evidence_archive(raw)


def test_archive_rejects_malformed_zip():
    with pytest.raises(Hold, match="archive"):
        read_evidence_archive(b"not a zip archive")


def test_bounded_command_rejects_overlarge_output_and_failure():
    outputs = iter(
        (
            ProcessOutput(0, b"HTTP/2 200\r\n\r\nabc\n"),
            ProcessOutput(0, b"HTTP/2 200\r\n\r\nabcd\n"),
            ProcessOutput(1, b""),
        )
    )
    transport = GhTransport(
        "/fixture/gh",
        REPO,
        "fixture-token",
        runner=lambda *_args, **_options: next(outputs),
    )
    client = EvidenceGitHub(REPO, transport=transport)
    assert client.artifact_archive(13766658345, 4) == b"abc\n"
    with pytest.raises(Hold, match="limit"):
        client.artifact_archive(13766658345, 4)
    with pytest.raises(Hold, match="command"):
        client.artifact_archive(13766658345, 4)


class TrustedCheckout:
    def __init__(self, root):
        self.root = root
        self.tracked = root / "tracked"
        self.tracked.write_text("initial")
        self.executable = root / VERIFIER
        self.executable.parent.mkdir(parents=True)
        self.revision = None
        self.files = {}
        self.assume_unchanged = set()

    @staticmethod
    def oid(kind, data):
        return sha1(f"{kind} {len(data)}\0".encode() + data).hexdigest()

    def commit(self):
        self.files = {
            path.relative_to(self.root).as_posix(): self.oid("blob", path.read_bytes())
            for path in (self.tracked, self.executable)
            if path.exists()
        }
        tree = b"100644 tracked\0" + bytes.fromhex(self.files["tracked"])
        if VERIFIER in self.files:
            nested = self.oid(
                "tree", b"100644 verify_pr.py\0" + bytes.fromhex(self.files[VERIFIER])
            )
            tools = self.oid("tree", b"40000 ci\0" + bytes.fromhex(nested))
            tree = b"40000 tools\0" + bytes.fromhex(tools) + tree
        tree_oid = self.oid("tree", tree)
        identity = b"Fixture <fixture@example.invalid> 1795622400 +0000"
        self.revision = self.oid(
            "commit",
            f"tree {tree_oid}\n".encode()
            + b"author "
            + identity
            + b"\ncommitter "
            + identity
            + b"\n\nfixture\n",
        )
        return self.revision

    def status(self):
        return b"".join(
            f" M {path}\n".encode()
            for path, oid in sorted(self.files.items())
            if path not in self.assume_unchanged
            and self.oid("blob", (self.root / path).read_bytes()) != oid
        )

    def head(self):
        return self.revision

    def entries(self, revision, path, *, maximum):
        assert revision == self.revision and path == VERIFIER and maximum == 4096
        if path in self.files:
            return (GitTreeEntry(path.encode(), "100644", "blob", self.files[path]),)
        return ()

    def hash_file(self, path):
        assert path == self.executable
        return self.oid("blob", path.read_bytes())


@pytest.fixture
def local_checkout(tmp_path, monkeypatch, request):
    active = True

    def reject(event, _args):
        if active and event in {
            "subprocess.Popen",
            "os.exec",
            "os.posix_spawn",
            "os.spawn",
            "os.system",
        }:
            raise AssertionError(f"Unexpected process during verifier fixture: {event}")

    def finish():
        nonlocal active
        active = False

    sys.addaudithook(reject)
    request.addfinalizer(finish)
    checkout = TrustedCheckout(tmp_path)

    def selected(root):
        assert root == checkout.root
        return checkout

    monkeypatch.setattr(verifier_module, "TrustedGit", selected)
    return checkout


def test_dirty_trusted_checkout_is_refused(tmp_path, local_checkout):
    executable = local_checkout.executable
    executable.write_text("delivered verifier")
    head = local_checkout.commit()
    assert checked_out_base(tmp_path, executable) == head
    local_checkout.tracked.write_text("changed")
    with pytest.raises(Hold, match="clean"):
        checked_out_base(tmp_path, executable)


def test_untracked_executable_cannot_impersonate_delivered_verifier(
    tmp_path, local_checkout
):
    executable = local_checkout.executable
    local_checkout.commit()
    executable.write_text("untracked verifier")
    assert local_checkout.status() == b""
    with pytest.raises(Hold, match="delivered verifier"):
        checked_out_base(tmp_path, executable)


def test_executing_bytes_are_compared_to_trusted_git_blob(tmp_path, local_checkout):
    executable = local_checkout.executable
    executable.write_text("delivered verifier")
    local_checkout.commit()
    local_checkout.assume_unchanged.add(VERIFIER)
    executable.write_text("substitute verifier")
    assert local_checkout.status() == b""
    with pytest.raises(Hold, match="executing verifier bytes"):
        checked_out_base(tmp_path, executable)
    local_checkout.assume_unchanged.remove(VERIFIER)
    assert local_checkout.status() == f" M {VERIFIER}\n".encode()


def test_cli_writes_dated_blocker_for_invalid_repo(tmp_path, monkeypatch, capsys):
    output = tmp_path / "result.json"
    filesystem = verifier_module._RECEIPT_FILESYSTEM
    selected = Mock(wraps=filesystem.write)
    monkeypatch.setattr(filesystem, "write", selected)
    assert (
        main(
            [
                "--repo",
                "invalid",
                "--pr",
                "108",
                "--target",
                TARGET,
                "--output",
                str(output),
            ]
        )
        == 1
    )
    result = json.loads(output.read_bytes())
    text = json.dumps(result, sort_keys=True, indent=2) + "\n"
    selected.assert_called_once_with(output, text)
    assert output.read_bytes() == text.replace("\n", linesep).encode("utf-8")
    assert capsys.readouterr().out == json.dumps(result, sort_keys=True) + "\n"
    assert result["status"] == "hold"
    assert "repository" in result["reason"]
    assert result["verified_at"].endswith("+00:00")


def test_v2_receipt_requires_exact_selection_and_execution(client):
    from types import SimpleNamespace

    from verify_pr import report_evidence

    subject, _ = read_evidence_archive(client.raw_archive)
    report = json.loads(subject)
    policy_raw = client.documents[f"git/blobs/{report['controls']['policy']}"]
    policy = json.loads(base64.b64decode(policy_raw["content"]))
    pull = SimpleNamespace(
        number=report["pr"],
        head=report["head"],
        base=report["base"],
        merge=report["tested"],
    )
    attempt = {"id": report["run"], "run_attempt": report["attempt"]}
    modules = ["packages/aitm-usage/tests/test_grok.py"]
    selection = _path_selection(report, "mapped", modules)
    selection.update(
        schema="aitm.path-selection/v2",
        paths=[
            {
                "path": "packages/aitm-usage/tests/fixtures/grok/headless.json",
                "reason": "Grok fixture reader",
                "disposition": "mapped",
                "tests": modules,
            }
        ],
    )
    report["selection"] = json.loads(json.dumps(selection))
    report["children"] = []
    report["result"].update(
        tests=1,
        baseline_tests=0,
        executed_test_ids=[f"{modules[0]}::test_run[one]"],
        skipped_test_ids=[],
    )

    def verify():
        return report_evidence(
            json.dumps(report).encode(),
            pull,
            attempt,
            report["tree"],
            policy,
            report["controls"],
            report["base_identity"],
            selection,
        )

    assert verify()
    report["selection"]["paths"][0]["reason"] = "stale rule"
    with pytest.raises(Hold, match="trusted base and tested tree"):
        verify()
    report["selection"] = selection
    report["result"]["executed_test_ids"] = ["elsewhere.py::test_other"]
    with pytest.raises(Hold, match="execution evidence"):
        verify()


def test_first_attempt_can_be_persisted_one_second_after_the_run(
    client, attempt_records
):
    selected, record = attempt_records
    selected["run_started_at"] = selected["created_at"]
    record["run_started_at"] = selected["run_started_at"]
    record["created_at"] = "2026-11-11T16:25:49Z"

    pull = live_pull(client, PR, TARGET)
    path, started, suite = read_attempt(client, pull, selected["workflow_id"], selected)
    assert path == ATTEMPT
    assert started.isoformat() == "2026-11-11T16:25:48+00:00"
    assert suite["id"] == SUITE


def test_evidence_rest_reads_repository_bound_pages_and_missing_resources():
    routes = []

    def runner(argv, *, body, credentials, timeout, limit):
        assert body is None and credentials["GH_TOKEN"] == "fixture-token"
        assert argv[:7] == (
            "/fixture/gh",
            "api",
            "--hostname",
            "github.com",
            "--include",
            "--method",
            "GET",
        )
        route = argv[-1]
        routes.append(route)
        responses = {
            "repos/kburson/aitm/pulls/108": b'HTTP/2 200\r\n\r\n{"number": 108}',
            "repos/kburson/aitm/actions/runs/7/attempts/2": b'HTTP/2 200\r\n\r\n{"id":7}',
            "repos/kburson/aitm/actions/runs/7/attempts/2/jobs?per_page=100": (
                b"HTTP/2 200\r\nLink: <https://api.github.com/repositories/1450406435/"
                b'actions/runs/7/attempts/2/jobs?page=2&per_page=100>; rel="next"\r\n\r\n'
                b'{"total_count":2,"jobs":[{"id":9}]}'
            ),
            "repos/kburson/aitm/actions/runs/7/attempts/2/jobs?page=2&per_page=100": (
                b'HTTP/2 200\r\n\r\n{"total_count":2,"jobs":[{"id":10}]}'
            ),
            "repos/kburson/aitm/actions/runs/7/artifacts?per_page=100": (
                b'HTTP/2 200\r\n\r\n{"total_count":1,"artifacts":[{"id":12}]}'
            ),
            "repos/kburson/aitm/actions/artifacts/12/zip": b"HTTP/2 200\r\n\r\nPK\x00\xff",
        }
        if route == "repos/kburson/aitm/pulls/404":
            return ProcessOutput(1, b'HTTP/2 404\r\n\r\n{"message":"private"}')
        return ProcessOutput(0, responses[route])

    transport = GhTransport("/fixture/gh", REPO, "fixture-token", runner=runner)
    client = EvidenceGitHub(REPO, transport=transport)
    assert client.pull_request(PR) == {"number": PR}
    assert client.attempt(7, 2) == {"id": 7}
    assert client.attempt_jobs(7, 2, REPO_ID) == [{"id": 9}, {"id": 10}]
    assert client.run_artifacts(7, REPO_ID) == [{"id": 12}]
    assert client.artifact_archive(12, 4) == b"PK\x00\xff"
    with pytest.raises(Hold, match="not-found"):
        client.pull_request(404)
    with pytest.raises(Hold, match="byte limit"):
        client.artifact_archive(12, 3)
    with pytest.raises(Hold, match="invalid artifact"):
        client.artifact_archive(True, 4)
    assert len(routes) == 8


@pytest.mark.parametrize(
    "path",
    [
        "repositories/1/actions/workflows/12/runs?event=schedule&per_page=100&page=2",
        "repositories/1450406435/actions/workflows/12/runs?event=push&per_page=100&page=2",
        "repositories/1450406435/actions/workflows/12/runs?event=schedule&per_page=100&page=3",
        "repositories/1450406435/actions/workflows/12/runs?event=schedule&per_page=100&page=2&page=3",
    ],
    ids=["wrong-repository", "changed-run-filter", "skipped-page", "duplicate-page"],
)
def test_evidence_rest_refuses_changed_pagination_context(path):
    calls = []

    def runner(argv, **_options):
        calls.append(argv[-1])
        return ProcessOutput(
            0,
            (
                f'HTTP/2 200\r\nLink: <https://api.github.com/{path}>; rel="next"\r\n\r\n'
                '{"total_count":1,"workflow_runs":[]}'
            ).encode(),
        )

    transport = GhTransport("/fixture/gh", REPO, "fixture-token", runner=runner)
    with pytest.raises(Hold, match="pagination"):
        EvidenceGitHub(REPO, transport=transport).workflow_runs(
            12, REPO_ID, event="schedule"
        )
    assert calls == [
        f"repos/{REPO}/actions/workflows/12/runs?event=schedule&per_page=100"
    ]


REPAIR = "6" * 40
REPAIR_WHEN = "2026-11-13T09:01:00Z"


def repair_documents(repo):
    plan, current = "1" * 40, "2" * 40
    plan_tree = "3" * 40
    delivery = {
        "status": "accepted",
        "target": recovery.intake.TARGET,
        "repository": repo,
        "repository_id": recovery.intake.REPOSITORY_ID,
        "workflow_id": recovery.intake.WORKFLOW_ID,
        "issue": 777,
        "pr": 22,
        "run_id": 31,
        "run_attempt": 2,
        "artifact_id": 41,
        "archive_digest": "a" * 64,
        "subject_digest": "b" * 64,
        "base": "4" * 40,
        "head": "5" * 40,
        "tested": "7" * 40,
        "tree": "8" * 40,
        "reviewed_tree": "8" * 40,
        "merge": REPAIR,
        "review": "plan/reviews/formal-review.md",
    }
    directory = ".aitm/stories/007/777/plan"
    receipt = f"{directory}/delivery.json"
    review = (
        "**Verdict: ACCEPTED.**\n"
        + " ".join(delivery[k] for k in ("base", "head", "tested", "tree"))
        + " [PR](/pull/22) [attempt](/actions/runs/31/attempts/2)"
    ).encode()
    delivery["review_sha256"] = sha256(review).hexdigest()
    raw = json.dumps(delivery).encode()
    verifier = {"status": "pass", **{key: delivery[key] for key in recovery.TUPLE}}
    compare_route = f"compare/{plan}...{current}"
    documents = {
        "branches/planning": {
            "name": "planning",
            "protected": True,
            "commit": {"sha": current},
        },
        compare_route: {
            "status": "ahead",
            "merge_base_commit": {"sha": plan},
            "base_commit": {"sha": plan},
        },
        f"git/commits/{plan}": {"sha": plan, "tree": {"sha": plan_tree}},
    }
    tree_route = f"git/trees/{plan_tree}?recursive=1"
    entries = []
    documents[tree_route] = {"sha": plan_tree, "truncated": False, "tree": entries}
    for path, payload in (
        (receipt, raw),
        (f"{directory}/reviews/formal-review.md", review),
        (f"{directory}/premerge-verifier.json", json.dumps(verifier).encode()),
    ):
        identity = sha1(f"blob {len(payload)}\0".encode() + payload).hexdigest()
        entries.append(
            {"path": path, "mode": "100644", "type": "blob", "sha": identity}
        )
        documents[f"git/blobs/{identity}"] = {
            "encoding": "base64",
            "content": base64.encodebytes(payload).decode(),
            "sha": identity,
            "size": len(payload),
        }
    documents["pulls/22"] = {
        "number": 22,
        "merged": True,
        "state": "closed",
        "base": {"ref": delivery["target"], "repo": {"id": delivery["repository_id"]}},
        "head": {"sha": delivery["head"], "repo": {"id": delivery["repository_id"]}},
        "merge_commit_sha": REPAIR,
        "merged_at": REPAIR_WHEN,
    }
    for identity in (delivery["tested"], REPAIR):
        documents[f"git/commits/{identity}"] = {
            "sha": identity,
            "tree": {"sha": delivery["tree"]},
            "parents": [{"sha": delivery["base"]}, {"sha": delivery["head"]}],
        }
    return documents, (
        plan,
        receipt,
        sha256(raw).hexdigest(),
        delivery["review_sha256"],
    )


@pytest.mark.parametrize(
    "fault",
    [
        None,
        "wrong-ancestry",
        "wrong-compared-base",
        "incomplete-tree",
        "mismatched-merge",
    ],
    ids=[
        "exact",
        "wrong-ancestry",
        "wrong-compared-base",
        "incomplete-tree",
        "mismatched-merge",
    ],
)
def test_repair_authentication_rest_routes(monkeypatch, fault):
    repo = "fixture-owner/fixture-repository"
    monkeypatch.setattr(recovery.intake, "REPO", repo)
    documents, evidence = repair_documents(repo)
    routes = list(documents)
    if fault in {"wrong-ancestry", "wrong-compared-base"}:
        key = "merge_base_commit" if fault == "wrong-ancestry" else "base_commit"
        documents[routes[1]][key]["sha"] = "9" * 40
        expected_error = "absent from protected planning"
        routes = routes[:2]
    elif fault == "incomplete-tree":
        documents[routes[3]]["truncated"] = True
        expected_error = "incomplete authenticated source tree"
        routes = routes[:4]
    elif fault == "mismatched-merge":
        documents[routes[-1]]["tree"]["sha"] = "9" * 40
        expected_error = "differs from reviewed tree and parents"

    calls = []

    def runner(argv, *, body, **_options):
        assert argv[:7] == (
            "/fixture/gh",
            "api",
            "--hostname",
            "github.com",
            "--include",
            "--method",
            "GET",
        )
        assert body is None
        prefix = f"repos/{repo}/"
        assert argv[-1].startswith(prefix)
        route = argv[-1].removeprefix(prefix)
        calls.append(route)
        return ProcessOutput(
            0, b"HTTP/2 200\r\n\r\n" + json.dumps(documents[route]).encode()
        )

    transport = GhTransport("/fixture/gh", repo, "fixture-token", runner=runner)

    def client(github):
        assert github.repo == repo
        return transport

    transaction = object()
    observation = object()
    store = SimpleNamespace(
        provenance="live", transaction=lambda: nullcontext(transaction)
    )

    def reconcile(
        actual_store, db, version, observed, repair, actor, token, *, evidence_ok
    ):
        assert (actual_store, db, version, observed) == (
            store,
            transaction,
            1,
            observation,
        )
        assert (actor, token, evidence_ok) == (None, None, fault is None)
        return repair

    monkeypatch.setattr(EvidenceGitHub, "_client", client)
    monkeypatch.setattr(recovery.intake, "observe_live", lambda: observation)
    monkeypatch.setattr(recovery, "_reconcile", reconcile)
    repair, problem = recovery.live_reconcile(store, 1, evidence)

    if fault is None:
        assert problem is None
        assert repair == {
            "pr": 22,
            "sha": REPAIR,
            "landed_at": REPAIR_WHEN,
            "receipt": evidence[2],
            "review": evidence[3],
            "planning": evidence[0],
            "head": "5" * 40,
            "tree": "8" * 40,
        }
    else:
        assert repair is None and expected_error in problem
    assert calls == routes


def test_repair_evidence_requires_exact_git_object_identifiers():
    repo = "fixture-owner/fixture-repository"

    def unexpected(*args, **kwargs):
        pytest.fail("invalid Git identifier reached REST transport")

    client = EvidenceGitHub(
        repo,
        transport=GhTransport("/fixture/gh", repo, "fixture-token", runner=unexpected),
    )
    sha = "1" * 40
    with pytest.raises(Hold, match="invalid comparison commit"):
        client.compare_commits("planning", sha)
    with pytest.raises(Hold, match="invalid comparison commit"):
        client.compare_commits(sha, "trunk")
    for read in (client.git_commit, client.git_tree_entries, client.git_blob):
        with pytest.raises(Hold, match="invalid Git object"):
            read(sha[:-1])


def test_hosted_timing_reads_both_endpoints_and_holds_on_disagreement(client):
    from verify_pr import observe_hosted_job_intervals

    receipt = client.check()
    with pytest.raises(Hold, match="incomplete hosted timing"):
        observe_hosted_job_intervals(client, receipt)

    for job in client.documents[JOBS][0]["jobs"]:
        finished = "2026-11-10T13:15:00Z"
        job["completed_at"] = finished
        client.documents[f"check-runs/{job['id']}"]["completed_at"] = finished

    result = observe_hosted_job_intervals(client, receipt)
    by_name = {row["name"]: row for row in result}
    assert set(by_name) == set(receipt["jobs"])
    python = by_name["python"]
    job_id = receipt["jobs"]["python"]
    assert python["job"] == job_id
    assert python["jobs_endpoint"] == JOBS
    assert python["check_endpoint"] == f"check-runs/{job_id}"
    assert python["jobs_record_sha256"] != python["check_record_sha256"]

    client.documents[f"check-runs/{job_id}"]["completed_at"] = "2026-07-01T00:00:00Z"
    with pytest.raises(Hold, match="timing disagrees"):
        observe_hosted_job_intervals(client, receipt)
