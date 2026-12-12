import base64
import json
from copy import deepcopy
from hashlib import sha1, sha256
from io import BytesIO
from zipfile import ZipFile

import pytest
from verify_pr import EvidenceGitHub, Hold

REPO = "kburson/aitm"
REPO_ID = 1450406435
WORKFLOW_ID = 419000001
WORKFLOW = ".github/workflows/delivery-pilot.yml"
WORKFLOW_BYTES = b"reviewed workflow bytes"
WORKFLOW_BLOB = sha1(b"blob 23\x00" + WORKFLOW_BYTES).hexdigest()
HEAD = "a" * 40
TREE = "b" * 40
REF = "refs/heads/pilot"
VALUE = "c" * 64
RUN = 48786783169
ATTEMPT = f"actions/runs/{RUN}/attempts/1"
JOB = 149989104579
SUITE = 131885906036
ARTIFACT = 8384
ACTOR = 1082467
GITHUB = f"https://github.com/{REPO}"
API = f"https://api.github.com/repos/{REPO}"
RUN_URL = f"{GITHUB}/actions/runs/{RUN}"
INVOCATION = f"{RUN_URL}/attempts/1"
WINDOW = "2026-12-11T12%3A54%3A22Z..2026-12-11T12%3A54%3A50Z"
LIST = (
    f"actions/workflows/{WORKFLOW_ID}/runs?head_sha={HEAD}"
    f"&event=workflow_dispatch&created={WINDOW}&per_page=100"
)
ARTIFACTS = f"actions/runs/{RUN}/artifacts?per_page=100"
JOBS = f"{ATTEMPT}/jobs?per_page=100"
CHECK = f"check-runs/{JOB}"
COMMIT = f"git/commits/{HEAD}"
TREE_ENDPOINT = f"git/trees/{TREE}?recursive=1"
BLOB = f"git/blobs/{WORKFLOW_BLOB}"
CREATED = "2026-12-11T12:54:22Z"
START = "2026-12-11T12:54:24Z"
JOB_START = "2026-12-11T12:54:28Z"
DONE = "2026-12-11T12:54:43Z"
ISSUER = "https://token.actions.githubusercontent.com"
PREDICATE = "https://slsa.dev/provenance/v1"
CERT_WORKFLOW = f"{GITHUB}/{WORKFLOW}@{REF}"


class Provider:
    def __init__(self):
        repository = {"id": REPO_ID, "full_name": REPO}
        outcome = {"status": "completed", "conclusion": "success"}
        run = {
            **outcome,
            "id": RUN,
            "run_attempt": 1,
            "workflow_id": WORKFLOW_ID,
            "path": WORKFLOW,
            "event": "workflow_dispatch",
            "head_branch": "pilot",
            "head_sha": HEAD,
            "actor": {"id": ACTOR},
            "repository": repository.copy(),
            "head_repository": repository.copy(),
            "check_suite_id": SUITE,
            "display_title": f"AITM #1148 dispatch {VALUE}",
            "created_at": CREATED,
            "run_started_at": START,
            "updated_at": DONE,
            "url": f"{API}/actions/runs/{RUN}",
            "html_url": RUN_URL,
        }
        app = {"id": 15368, "slug": "github-actions"}
        job = {
            **outcome,
            "id": JOB,
            "name": "pilot",
            "head_sha": HEAD,
            "started_at": JOB_START,
            "completed_at": DONE,
        }
        self.documents = {
            "": {**repository, "default_branch": "trunk"},
            f"actions/workflows/{WORKFLOW_ID}": {
                "id": WORKFLOW_ID,
                "path": WORKFLOW,
                "state": "active",
            },
            "git/ref/heads/pilot": {
                "ref": REF,
                "object": {"type": "commit", "sha": HEAD},
            },
            "git/ref/heads/trunk": {
                "ref": "refs/heads/trunk",
                "object": {"type": "commit", "sha": HEAD},
            },
            ATTEMPT: deepcopy(run),
            f"check-suites/{SUITE}": {
                **outcome,
                "id": SUITE,
                "app": app.copy(),
                "head_sha": HEAD,
            },
            CHECK: {**job, "app": app.copy(), "check_suite": {"id": SUITE}},
            COMMIT: {"sha": HEAD, "tree": {"sha": TREE}},
            TREE_ENDPOINT: {
                "sha": TREE,
                "truncated": False,
                "tree": [
                    {
                        "path": WORKFLOW,
                        "type": "blob",
                        "mode": "100644",
                        "sha": WORKFLOW_BLOB,
                    }
                ],
            },
            BLOB: {
                "sha": WORKFLOW_BLOB,
                "encoding": "base64",
                "size": len(WORKFLOW_BYTES),
                "content": base64.b64encode(WORKFLOW_BYTES).decode(),
            },
        }
        self.pages = {
            LIST: [{"total_count": 1, "workflow_runs": [run]}],
            JOBS: [
                {
                    "total_count": 1,
                    "jobs": [
                        {
                            **job,
                            "run_id": RUN,
                            "run_attempt": 1,
                            "labels": ["ubuntu-24.04"],
                        }
                    ],
                }
            ],
        }
        self.proof = {
            "schema": "aitm.delivery-pilot-result/v1",
            "dispatch_value": VALUE,
            "run_id": RUN,
            "run_attempt": 1,
            "candidate": HEAD,
            "tree": TREE,
            "validation": "success",
        }
        self.cert = {
            "issuer": ISSUER,
            "sourceRepositoryIdentifier": str(REPO_ID),
            "sourceRepositoryURI": GITHUB,
            "sourceRepositoryDigest": HEAD,
            "sourceRepositoryRef": REF,
            "sourceRepositoryVisibilityAtSigning": "public",
            "buildSignerURI": CERT_WORKFLOW,
            "buildSignerDigest": HEAD,
            "buildConfigURI": CERT_WORKFLOW,
            "buildConfigDigest": HEAD,
            "buildTrigger": "workflow_dispatch",
            "runInvocationURI": INVOCATION,
            "runnerEnvironment": "github-hosted",
        }
        self.signing_time = "2026-12-11T12:54:41Z"
        self.bundle = b"Sigstore bundle"
        self.set_archive()

    def set_archive(self, *, members=None):
        self.subject = json.dumps(
            self.proof, sort_keys=True, separators=(",", ":")
        ).encode()
        evidence = [
            ("pilot-result.json", self.subject),
            ("attestation.sigstore.json", self.bundle),
        ]
        raw = BytesIO()
        with ZipFile(raw, "w") as archive:
            for name, body in evidence if members is None else members:
                archive.writestr(name, body)
        self.archive = raw.getvalue()
        self.pages[ARTIFACTS] = [
            {
                "total_count": 1,
                "artifacts": [
                    {
                        "id": ARTIFACT,
                        "name": "aitm-delivery-pilot-a1",
                        "expired": False,
                        "created_at": "2026-12-11T12:54:42Z",
                        "size_in_bytes": len(self.archive),
                        "digest": "sha256:" + sha256(self.archive).hexdigest(),
                        "workflow_run": {
                            "id": RUN,
                            "head_branch": "pilot",
                            "head_sha": HEAD,
                            "repository_id": REPO_ID,
                            "head_repository_id": REPO_ID,
                        },
                    }
                ],
            }
        ]

    def rest(self, endpoint, max_body=None):
        if endpoint == f"actions/artifacts/{ARTIFACT}/zip":
            assert max_body is not None
            return self.archive
        return json.dumps(self.documents[endpoint]).encode()

    def rest_pages(self, endpoint, *, repository_id):
        assert repository_id == REPO_ID
        return deepcopy(self.pages[endpoint])

    def verify(self, subject, bundle, claim):
        assert subject == self.subject
        assert (claim.repository, claim.workflow, claim.issuer, claim.predicate) == (
            REPO,
            WORKFLOW,
            ISSUER,
            PREDICATE,
        )
        assert (claim.ref, claim.digest) == (REF, HEAD)
        if bundle != b"Sigstore bundle":
            raise Hold("signature verification failed")
        return [
            {
                "verificationResult": {
                    "signature": {"certificate": self.cert},
                    "statement": {
                        "predicateType": PREDICATE,
                        "subject": [
                            {
                                "name": "pilot-result.json",
                                "digest": {"sha256": sha256(subject).hexdigest()},
                            }
                        ],
                    },
                    "verifiedTimestamps": [{"timestamp": self.signing_time}],
                }
            }
        ]


def pilot_claim():
    import delivery_pilot_evidence as pilot

    return pilot.PilotClaim(
        repository_id=REPO_ID,
        workflow_id=WORKFLOW_ID,
        ref=REF,
        candidate=HEAD,
        tree=TREE,
        workflow_blob=WORKFLOW_BLOB,
        workflow_sha256=sha256(WORKFLOW_BYTES).hexdigest(),
        actor_id=ACTOR,
    )


def read(provider, *, run_id=None):
    import delivery_pilot_evidence as pilot

    return pilot.read_pilot_evidence(
        EvidenceGitHub(REPO, transport=provider),
        pilot_claim(),
        VALUE,
        sent_at="2026-12-11T12:54:22.900509+00:00",
        acknowledged_run_id=run_id,
        observed_at="2026-12-11T12:54:50+00:00",
        attestor=provider,
    )


@pytest.mark.parametrize("run_id", [None, RUN], ids=["lost-ack", "acknowledged"])
def test_qualifies_exact_successful_attempt_from_authenticated_reads(run_id):
    provider = Provider()
    receipt = read(provider, run_id=run_id)
    assert receipt["run_id"] == RUN
    assert receipt["run_attempt"] == 1
    assert receipt["invocation"] == INVOCATION
    assert receipt["artifact_id"] == ARTIFACT
    assert receipt["subject_sha256"] == sha256(provider.subject).hexdigest()
    assert receipt["job"]["started_at"] == "2026-12-11T12:54:28+00:00"
    assert receipt["job"]["completed_at"] == "2026-12-11T12:54:43+00:00"
    assert VALUE not in json.dumps(receipt)


@pytest.mark.parametrize("change", ["suffix", "case", "extra-space"])
def test_title_must_equal_the_entire_canonical_title(change):
    provider = Provider()
    run = provider.pages[LIST][0]["workflow_runs"][0]
    title = run["display_title"]
    run["display_title"] = {
        "suffix": title + " suffix",
        "case": title.upper(),
        "extra-space": title + " ",
    }[change]
    with pytest.raises(Hold, match="exact title"):
        read(provider)


@pytest.mark.parametrize("run_id", [None, RUN], ids=["lost-ack", "acknowledged"])
def test_failed_duplicate_on_second_page_blocks_an_otherwise_qualified_run(run_id):
    provider = Provider()
    original = provider.pages[LIST][0]["workflow_runs"][0]
    second = {
        **original,
        "id": RUN + 1,
        "conclusion": "failure",
        "actor": {"id": ACTOR + 1},
        "url": f"{API}/actions/runs/{RUN + 1}",
        "html_url": f"{GITHUB}/actions/runs/{RUN + 1}",
    }
    provider.pages[LIST][0]["total_count"] = 2
    provider.pages[LIST].append({"total_count": 2, "workflow_runs": [second]})
    with pytest.raises(Hold, match="exact title"):
        read(provider, run_id=run_id)


def test_incomplete_inventory_blocks_acknowledged_run():
    provider = Provider()
    provider.pages[LIST][0]["total_count"] = 2
    with pytest.raises(Hold, match="incomplete workflow_runs pagination"):
        read(provider, run_id=RUN)


def test_acknowledged_run_id_must_agree_with_exact_title():
    with pytest.raises(Hold, match="acknowledged run"):
        read(Provider(), run_id=RUN + 1)


def test_a_successful_rerun_cannot_substitute_for_attempt_one():
    provider = Provider()
    provider.documents[ATTEMPT]["run_attempt"] = 2
    with pytest.raises(Hold, match="attempt 1"):
        read(provider)


def test_duplicate_appearing_during_readback_blocks_qualification():
    provider = Provider()
    verify = provider.verify

    def verify_after_second_run_is_visible(subject, bundle, claim):
        original = provider.pages[LIST][0]["workflow_runs"][0]
        provider.pages[LIST][0] = {
            "total_count": 2,
            "workflow_runs": [
                original,
                {
                    **original,
                    "id": RUN + 1,
                    "url": f"{API}/actions/runs/{RUN + 1}",
                    "html_url": f"{GITHUB}/actions/runs/{RUN + 1}",
                },
            ],
        }
        return verify(subject, bundle, claim)

    provider.verify = verify_after_second_run_is_visible
    with pytest.raises(Hold, match="exact title"):
        read(provider)


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("buildSignerURI", f"{GITHUB}/.github/workflows/ci.yml@{REF}"),
        ("buildSignerDigest", "d" * 40),
        ("buildConfigURI", f"{GITHUB}/{WORKFLOW}@refs/heads/trunk"),
        ("buildConfigDigest", "d" * 40),
        ("runInvocationURI", f"{RUN_URL}/attempts/2"),
    ],
)
def test_rejects_wrong_verified_provenance_despite_same_run_head(key, value):
    provider = Provider()
    provider.cert[key] = value
    with pytest.raises(Hold, match=key):
        read(provider)


def test_rejects_signature_that_predates_attempt_start():
    provider = Provider()
    provider.signing_time = "2026-12-11T12:54:23Z"
    with pytest.raises(Hold, match="timestamp"):
        read(provider)


def test_rejects_missing_bundle():
    provider = Provider()
    provider.set_archive(members=[("pilot-result.json", provider.subject)])
    with pytest.raises(Hold, match="archive member"):
        read(provider)


def test_rejects_invalid_signature():
    provider = Provider()
    provider.bundle = b"wrong signature"
    provider.set_archive()
    with pytest.raises(Hold, match="signature verification failed"):
        read(provider)


@pytest.mark.parametrize(
    ("field", "value"),
    [("tree", "d" * 40), ("dispatch_value", "e" * 64), ("run_attempt", 2)],
)
def test_rejects_verified_subject_for_different_delivery(field, value):
    provider = Provider()
    provider.proof[field] = value
    provider.set_archive()
    with pytest.raises(Hold, match="exact pilot result"):
        read(provider)


def test_rejects_archive_digest_disagreement():
    provider = Provider()
    provider.pages[ARTIFACTS][0]["artifacts"][0]["digest"] = "sha256:" + "d" * 64
    with pytest.raises(Hold, match="archive size or digest"):
        read(provider)


def test_rejects_job_and_check_end_time_disagreement():
    provider = Provider()
    provider.documents[CHECK]["completed_at"] = "2026-12-11T12:54:44Z"
    with pytest.raises(Hold, match="job and check run"):
        read(provider)


def test_rejects_wrong_raw_workflow_bytes_at_signed_candidate():
    provider = Provider()
    provider.documents[BLOB]["content"] = base64.b64encode(
        b"other workflow bytes"
    ).decode()
    with pytest.raises(Hold, match="blob content"):
        read(provider)


def test_live_ref_must_still_point_to_the_enrolled_candidate():
    import delivery_pilot_evidence as pilot

    provider = Provider()
    github = EvidenceGitHub(REPO, transport=provider)
    pilot.validate_pilot_ref(github, pilot_claim())
    provider.documents["git/ref/heads/pilot"]["object"]["sha"] = "e" * 40
    with pytest.raises(Hold, match="pilot dispatch ref moved"):
        pilot.validate_pilot_ref(github, pilot_claim())


def test_rejects_job_on_a_different_runner_image():
    provider = Provider()
    provider.pages[JOBS][0]["jobs"][0]["labels"] = ["ubuntu-latest"]
    with pytest.raises(Hold, match="job and check run"):
        read(provider)


def test_malformed_verified_certificate_holds_delivery():
    provider = Provider()
    provider.cert = None
    with pytest.raises(Hold, match="verified certificate"):
        read(provider)
