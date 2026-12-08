"""Run bounded, read-only story validation for an exact reviewed input."""

import argparse
import json
import os
import re
import stat
import subprocess
import tarfile
from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass
from hashlib import sha1, sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Protocol

from ci_advisory import REPO, REPOSITORY_ID, TARGET
from path_map import TrustedGit
from pytest_launcher import PytestOptions, PytestRuntime
from python_gate import _outcomes
from tia.process import UvRuntime
from verify_pr import (
    EvidenceGitHub,
    blob,
    commit,
    digest,
    positive,
    regular_blob,
    require,
    tree_entries,
)

PATH = ".github/workflows/fast-story-shadow.yml"
PLAN = ".aitm/stories/002/292/plan"
SCHEMA = "aitm.ci-fast-story-shadow/v1"
PARAMETERS = ("base", "head", "tested", "tree")
DOC = re.compile(
    rb"docs/(?:[a-zA-Z0-9][a-zA-Z0-9_.-]*/)*[a-zA-Z0-9][a-zA-Z0-9_.-]*\.md"
)
CLI = "tools/ci/tests/test_cli_evidence.py::test_usage_console_help"
SIGNER = (
    "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIHUMiV961oHTv1SdmEHM/VPEgl2xVUgt3x1XDcT75asG"
)
PRINCIPAL = "aitm-fast-shadow-sar"
NAMESPACE = "aitm-fast-story-admission"
PROFILES = ("packages/aitm-usage/tests", "tools/ci/tests")
PRODUCT = Path("packages/aitm-usage")


def classify_diff(raw):
    parts = raw.split(b"\0")
    if parts[-1] or len(parts) < 3 or len(parts) % 2 != 1:
        return ()
    paths = []
    for header, path in zip(parts[0:-1:2], parts[1:-1:2]):
        fields = header.split()
        if len(fields) != 5 or not DOC.fullmatch(path):
            return ()
        mode, new_mode, _, _, status = fields
        if new_mode != b"100644" or (mode, status) not in {
            (b":000000", b"A"),
            (b":100644", b"M"),
        }:
            return ()
        paths.append(path.decode("ascii"))
    return tuple(paths)


def reviewed_tuple(admission, review):
    require(
        isinstance(admission, dict)
        and set(admission) == {"schema", "pr", "review_sha256", *PARAMETERS}
        and admission["schema"] == "aitm.fast-story-admission/v1"
        and positive(admission["pr"])
        and all(digest(admission[key]) for key in PARAMETERS),
        "invalid admission tuple",
    )
    require(
        b"**Verdict: ACCEPTED.**" in review
        and f"https://github.com/{REPO}/pull/{admission['pr']})".encode() in review
        and sha256(review).hexdigest() == admission["review_sha256"]
        and all(admission[key].encode() in review for key in PARAMETERS),
        "independent review does not bind this admission",
    )
    return {key: admission[key] for key in ("pr", *PARAMETERS)}


def phase_evidence(document, expected, child_labels):
    require(document.get("collected") == expected, "execution inventory disagrees")
    outcomes, errors = _outcomes(document, {})
    require(not errors and set(outcomes) == set(expected), "incomplete exact outcomes")
    children = document["children"]
    require(
        all(
            isinstance(child, dict)
            and positive(child.get("pid"))
            and type(child.get("returncode")) is int
            and child["returncode"] == 0
            and isinstance(child.get("label"), str)
            for child in children
        )
        and len({child["pid"] for child in children}) == len(children)
        and Counter(child["label"] for child in children) == Counter(child_labels),
        "required native children disagree",
    )
    return outcomes


class SSHSignatureVerifier(Protocol):
    def verify(
        self,
        raw: bytes,
        signature: bytes,
        *,
        principal: str,
        signer: str,
        namespace: str,
    ) -> bool: ...


class NativeSSHSignatureVerifier:
    """Verify detached signatures with the host SSH runtime and private scratch."""

    def verify(
        self,
        raw: bytes,
        signature: bytes,
        *,
        principal: str,
        signer: str,
        namespace: str,
    ) -> bool:
        with TemporaryDirectory(prefix="aitm-shadow-review-") as directory:
            folder = Path(directory)
            signers = folder / "allowed-signers"
            signers.write_bytes(f"{principal} {signer.strip()}\n".encode())
            detached = folder / "manifest.sig"
            detached.write_bytes(signature)
            result = subprocess.run(
                [
                    "/usr/bin/ssh-keygen",
                    "-Y",
                    "verify",
                    "-f",
                    str(signers),
                    "-I",
                    principal,
                    "-n",
                    namespace,
                    "-s",
                    str(detached),
                ],
                input=raw,
                capture_output=True,
            )
        return result.returncode == 0


def verify_admission_signature(
    raw: bytes, signature: bytes, *, verifier: SSHSignatureVerifier | None = None
) -> None:
    selected = NativeSSHSignatureVerifier() if verifier is None else verifier
    require(
        selected.verify(
            raw, signature, principal=PRINCIPAL, signer=SIGNER, namespace=NAMESPACE
        ),
        "independent admission signature is invalid",
    )


def admission_from_planning(
    github, planning_commit, *, verifier: SSHSignatureVerifier | None = None
):
    require(digest(planning_commit), "invalid planning revision")
    branch = github.document("branches/planning")
    require(
        branch["protected"] is True and branch["name"] == "planning",
        "planning is unprotected",
    )
    current = branch["commit"]["sha"]
    if planning_commit != current:
        comparison = github.document(f"compare/{planning_commit}...{current}")
        require(
            comparison["status"] == "ahead"
            and comparison["merge_base_commit"]["sha"] == planning_commit,
            "admission revision is outside protected planning history",
        )
    tree = commit(github, planning_commit)["tree"]["sha"]
    entries = tree_entries(github, tree)
    raw = blob(github, regular_blob(entries, f"{PLAN}/shadow-admission.json"))
    signed = blob(github, regular_blob(entries, f"{PLAN}/shadow-admission.json.sig"))
    verify_admission_signature(raw, signed, verifier=verifier)
    review = blob(github, regular_blob(entries, f"{PLAN}/shadow-admission-review.md"))
    return reviewed_tuple(json.loads(raw), review)


def verify_live_subject(github, subject):
    repo = github.document("")
    require(
        repo["id"] == REPOSITORY_ID
        and repo["full_name"] == REPO
        and repo["default_branch"] == TARGET,
        "repository identity changed",
    )
    branch = github.document(f"branches/{TARGET}")
    pull = github.pull_request(subject["pr"])
    require(
        branch["protected"] is True
        and branch["commit"]["sha"] == subject["base"]
        and pull["number"] == subject["pr"]
        and pull["state"] == "open"
        and pull["base"]["ref"] == TARGET
        and pull["base"]["sha"] == subject["base"]
        and pull["base"]["repo"]["id"] == pull["head"]["repo"]["id"] == REPOSITORY_ID
        and pull["head"]["sha"] == subject["head"]
        and pull["merge_commit_sha"] == subject["tested"],
        "live pull request no longer matches the reviewed subject",
    )


class FastShadowMergeFetch:
    """Fetch only the reviewed pull request's merge ref into FETCH_HEAD."""

    def fetch_merge(self, root: Path, pull_number: int) -> None:
        require(positive(pull_number), "invalid pull request number")
        subprocess.check_output(
            [
                "git",
                "-C",
                str(root),
                "fetch",
                "--no-tags",
                "origin",
                f"refs/pull/{pull_number}/merge",
            ]
        )


class FastShadowEvidenceFilesystem:
    """Read selected policy and receipt bytes, and write the final receipt."""

    def read(self, path: Path) -> bytes:
        return path.read_bytes()

    def write_receipt(self, path: Path, contents: str) -> None:
        path.write_text(contents)


merge_fetch = FastShadowMergeFetch()
evidence_filesystem = FastShadowEvidenceFilesystem()


@dataclass(frozen=True, slots=True)
class WorkspaceEntry:
    name: bytes
    mode: int
    content: bytes


class FastShadowWorkspaceFilesystem:
    """Own the private shadow workspace and its materialized source bytes."""

    def prepare(self, work: Path) -> None:
        for directory in ("source", "fixtures", "receipts", "home", "temp"):
            (work / directory).mkdir()

    def materialize(self, checkout: Path, contents: bytes) -> None:
        with tarfile.open(fileobj=BytesIO(contents)) as archive:
            archive.extractall(checkout, filter="data")

    def checkout_entries(self, root: Path) -> Iterator[WorkspaceEntry]:
        for path in root.rglob("*"):
            if path.is_symlink():
                mode, content = stat.S_IFLNK, os.fsencode(os.readlink(path))
            elif path.is_dir():
                continue
            else:
                mode = path.lstat().st_mode
                content = path.read_bytes() if stat.S_ISREG(mode) else b""
            yield WorkspaceEntry(os.fsencode(path.relative_to(root)), mode, content)

    def digest_entries(self, root: Path) -> Iterator[WorkspaceEntry]:
        for path in sorted(root.rglob("*")):
            if path.is_dir() and not path.is_symlink():
                continue
            name = os.fsencode(path.relative_to(root))
            content = (
                os.fsencode(os.readlink(path))
                if path.is_symlink()
                else path.read_bytes()
            )
            yield WorkspaceEntry(name, path.lstat().st_mode, content)


workspace_filesystem = FastShadowWorkspaceFilesystem()
workspace_uv = UvRuntime()


def verify_checkout(root, entries):
    expected = {}
    for entry in entries.removesuffix(b"\0").split(b"\0"):
        header, name = entry.split(b"\t", 1)
        mode, kind, oid = header.split()
        require(kind == b"blob", "archive contains an unsupported Git entry")
        expected[name] = mode, oid
    actual = {}
    for entry in workspace_filesystem.checkout_entries(root):
        if stat.S_ISLNK(entry.mode):
            mode = b"120000"
        else:
            require(stat.S_ISREG(entry.mode), "archive contains a nonregular file")
            mode = b"100755" if entry.mode & stat.S_IXUSR else b"100644"
        header = f"blob {len(entry.content)}\0".encode()
        actual[entry.name] = (
            mode,
            sha1(header + entry.content).hexdigest().encode(),
        )
    require(
        actual == expected,
        "materialized archive differs from exact Git paths and blobs",
    )


def source_digest(root):
    result = sha256()
    for entry in workspace_filesystem.digest_entries(root):
        result.update(
            b"\0".join(
                (entry.name, str(entry.mode).encode(), sha256(entry.content).digest())
            )
        )
    return result.hexdigest()


def collect_or_execute(
    root, cwd, scratch, python, environment, name, targets, *, collect
):
    output = scratch / f"{name}.json"
    env = {
        **environment,
        "PYTHONPATH": f"{root / 'tools/ci'}:{cwd / PRODUCT / 'src'}",
        "AITM_CI_CHILD_EVIDENCE": "1",
    }
    pytest = PytestRuntime(
        root=cwd,
        observer="pytest_evidence",
        config=cwd / PRODUCT / "pyproject.toml",
        cwd=cwd,
        executable=python,
    )
    invoke = pytest.collect if collect else pytest.run
    command = invoke(
        targets,
        output,
        options=PytestOptions(
            fixtures=scratch.parent / "fixtures" / name,
            traceback="long",
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
        ),
        environment=env,
    )
    if command.returncode or name == "selected":
        print(command.stdout.decode(errors="replace"), end="", flush=True)
    command.check_returncode()
    document = json.loads(evidence_filesystem.read(output))
    print(f"{name} reported {len(document['collected'])} collected IDs", flush=True)
    return document


def collection(document):
    rows = document["collected"]
    require(
        document["schema"] == "aitm.pytest-evidence/v1"
        and document["exit_code"] == 0
        and isinstance(rows, list)
        and rows
        and len(rows) == len(set(rows))
        and not document["children"]
        and not document["deselected"]
        and not document["reports"],
        "complete collection evidence unavailable",
    )
    return rows


def execute(root, work, tested):
    workspace_filesystem.prepare(work)
    candidate = work / "source"
    reader = TrustedGit(root)
    workspace_filesystem.materialize(candidate, reader.archive(tested))
    verify_checkout(candidate, reader.raw_tree(tested))
    before = source_digest(candidate)
    env = {
        name: os.environ[name]
        for name in ("PATH", "LANG", "LC_ALL", "UV_PYTHON_INSTALL_DIR")
        if name in os.environ
    }
    env.update(
        HOME=str(work / "home"),
        TMPDIR=str(work / "temp"),
        PYTHONDONTWRITEBYTECODE="1",
        PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
        UV_PROJECT_ENVIRONMENT=str(work / "venv"),
    )
    workspace_uv.sync_locked_workspace(
        candidate, candidate / PRODUCT, "3.13.9", environment=env
    )
    python = work / "venv/bin/python"
    receipts = work / "receipts"
    trusted = collect_or_execute(
        root, root, receipts, python, env, "trusted", PROFILES, collect=True
    )
    tested_inventory = collect_or_execute(
        root,
        candidate,
        receipts,
        python,
        env,
        "tested",
        PROFILES,
        collect=True,
    )
    inventory = collection(trusted)
    require(
        collection(tested_inventory) == inventory,
        "trusted and candidate collections disagree",
    )
    policy = json.loads(evidence_filesystem.read(root / "tools/ci/policy.json"))
    mandatory = set(policy["required_tests"]) | {CLI}
    chosen = [row for row in inventory if row in mandatory]
    require(set(chosen) == mandatory, "mandatory inventory incomplete")
    raw = collect_or_execute(
        root, candidate, receipts, python, env, "selected", chosen, collect=False
    )
    outcomes = phase_evidence(raw, chosen, policy["required_children"])
    require(
        source_digest(candidate) == before, "tested source mutated during execution"
    )
    return {
        "selected": chosen,
        "mandatory": sorted(mandatory),
        "outcomes": outcomes,
        "trusted_collection": trusted,
        "tested_collection": tested_inventory,
        "execution": raw,
    }


def run(
    github, root, work, planning_commit, *, verifier: SSHSignatureVerifier | None = None
):
    require(
        os.environ.get("GITHUB_REPOSITORY") == REPO
        and os.environ.get("GITHUB_REF") == f"refs/heads/{TARGET}"
        and os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch"
        and os.environ.get("GITHUB_WORKFLOW_REF")
        == f"{REPO}/{PATH}@refs/heads/{TARGET}",
        "untrusted shadow workflow route",
    )
    subject = admission_from_planning(github, planning_commit, verifier=verifier)
    verify_live_subject(github, subject)
    reader = TrustedGit(root)
    require(
        reader.head() == subject["base"]
        and os.environ.get("GITHUB_SHA") == subject["base"]
        and os.environ.get("GITHUB_WORKFLOW_SHA") == subject["base"],
        "controller checkout differs from current protected base",
    )
    merge_fetch.fetch_merge(root, subject["pr"])
    tested = subject["tested"]
    require(
        reader.fetched_commit() == tested
        and reader.parents(tested) == (subject["base"], subject["head"])
        and reader.tree(tested) == subject["tree"],
        "synthetic tested commit disagrees with reviewed subject",
    )
    raw = reader.raw_diff(subject["base"], tested)
    changed = classify_diff(raw)
    result = execute(root, work, tested) if changed else None
    verify_live_subject(github, subject)
    return {
        "schema": SCHEMA,
        "repository_id": REPOSITORY_ID,
        "planning_commit": planning_commit,
        "scope": "advisory",
        "mode": "selected" if changed else "full-required",
        "run_id": int(os.environ["GITHUB_RUN_ID"]),
        "attempt": int(os.environ["GITHUB_RUN_ATTEMPT"]),
        "subject": subject,
        "docs_paths": changed,
        "result": result,
    }


def main(*, verifier: SSHSignatureVerifier | None = None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("admission")
    parser.add_argument("work", type=Path)
    parser.add_argument("receipt", type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    decision = run(
        EvidenceGitHub(REPO), root, args.work, args.admission, verifier=verifier
    )
    evidence_filesystem.write_receipt(
        args.receipt, json.dumps(decision, indent=2, sort_keys=True) + "\n"
    )
    print(
        f"Fast story shadow for PR {decision['subject']['pr']} returned {decision['mode']}"
    )


if __name__ == "__main__":
    main()
