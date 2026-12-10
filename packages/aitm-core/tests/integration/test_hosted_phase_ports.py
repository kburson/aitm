"""Exercise qualified hosted phase inputs through fresh installed CLI processes."""

import os
from json import dumps, loads
from zipfile import ZipFile

from aitm_core.events import core_reducers, fold
from aitm_core.rules.trips import current_attempt
from aitm_core.setup.init import _active_installation
from aitm_core.verification.guards import latest_managed_pre_push
from tests.integration import test_local_pickup as pickup
from tests.integration.test_c01 import installed as installed
from tests.integration.test_c01 import installed_env, invoke
from tests.integration.test_c08 import git

EXTENSION = """
from json import loads

from aitm_core.ext.api import Extension, ManagedLifecycleRegistration
from aitm_core.managed.lifecycle_runtime import HostedPhaseInvocation, ManagedLifecycleAccess
from aitm_core.models.attempts import ExecutionCandidate, SourceSnapshot
from aitm_core.services import ServicePorts
from aitm_core.verification.guards import (
    CandidateVerification, HostedCandidate, LocalCandidateProof, VerificationBasis,
)

class LegacyRuntime:
    def resolve(self, operation, expected):
        return None

class PhaseRuntime(LegacyRuntime):
    def __init__(self, installation, policy, state):
        self.installation, self.policy, self.state = installation, policy, state

    def resolve_hosted_phase(self, request):
        state = self.state
        access = ManagedLifecycleAccess(
            self.installation, state["story"], state["session"], request.operation,
            binding=state["binding"], generation=state["generation"],
        )
        if request.operation == "test":
            return HostedPhaseInvocation(access, ServicePorts())

        candidate = ExecutionCandidate.model_validate(state["candidate"])
        hosted = HostedCandidate(
            state["repository"], 1, state["ref"], state["base"],
            candidate.source, SourceSnapshot.model_validate(state["tested"]),
        )

        def basis(call):
            return VerificationBasis(
                state["story"], state["attempt"], state["generation"], candidate,
                self.policy.source.digest, "story-tagged", True, hosted,
            )

        def local(current):
            return LocalCandidateProof(
                current.story, current.attempt, current.generation, current.candidate,
                current.policy, "passed",
            )

        def observe(target):
            with (self.installation.repository.common_directory() / "host-reads").open("a") as log:
                log.write(target.source.commit + "\\n")
            return (hosted, state["check"])

        return HostedPhaseInvocation(
            access, ServicePorts(candidate_verification=CandidateVerification(basis, local, observe)),
        )

def factory(installation, policy):
    record = installation.repository.common_directory() / "phase-scope.json"
    state = loads(record.read_bytes())
    if state["mode"] == "legacy":
        return LegacyRuntime()
    return PhaseRuntime(installation, policy, state)

def manifest():
    return Extension(
        name="fixture-phase", namespace="fixture-phase", version="1.0.0",
        requires_core=">=0.1", managed_lifecycle=ManagedLifecycleRegistration(factory=factory),
    )
"""


def _install_phase_extension(work, bin_dir):
    wheel = work / "fixture_phase-1.0.0-py3-none-any.whl"
    metadata = "fixture_phase-1.0.0.dist-info"
    with ZipFile(wheel, "w") as archive:
        archive.writestr("fixture_phase.py", EXTENSION)
        archive.writestr(
            f"{metadata}/METADATA",
            "Metadata-Version: 2.1\nName: fixture-phase\nVersion: 1.0.0\n",
        )
        archive.writestr(
            f"{metadata}/WHEEL",
            "Wheel-Version: 1.0\nRoot-Is-Purelib: true\nTag: py3-none-any\n",
        )
        archive.writestr(
            f"{metadata}/entry_points.txt",
            "[aitm.extensions]\nfixture-phase = fixture_phase:manifest\n",
        )
        archive.writestr(f"{metadata}/RECORD", "")
    process = invoke(
        "uv",
        "pip",
        "install",
        "--offline",
        "--no-deps",
        "--python",
        bin_dir / "python",
        wheel,
        cwd=work,
    )
    assert process.returncode == 0, process.stderr


def test_installed_hosted_phase_runtime_keeps_its_scope(
    installed, tmp_path, monkeypatch
):
    work, bin_dir = installed
    _install_phase_extension(work, bin_dir)
    env = installed_env(bin_dir)
    env.update(
        PATH=os.pathsep.join((env["PATH"], os.environ["PATH"])),
        GIT_ALLOW_PROTOCOL="file",
        UV_OFFLINE="1",
    )

    def cli(root, *args):
        process = invoke(bin_dir / "aitm", "--json", *map(str, args), cwd=root, env=env)
        assert process.stdout, (args, process.stderr)
        return loads(process.stdout), process.returncode

    monkeypatch.setattr(pickup, "cli", cli)
    case = pickup.setup_pickup(tmp_path, pickup.PROFILE)
    root, repo = case.repo.root, case.repo
    result, status = case.promote()
    assert (result["local"], status) == ("completed", 0), result
    assert not git(root, "remote")

    config = root / ".aitm.toml"
    original = config.read_text()
    hosted = (
        original.replace('githost = "none"', 'githost = "fixture-phase"')
        .replace("enabled = []", 'enabled = ["fixture-phase"]')
        .replace('command = "uv run pytest"', 'command = "uv run python checker.py"')
        .replace('prepare_network = "deny"', 'prepare_network = "allow"')
    )
    assert 'enabled = ["fixture-phase"]' in hosted
    assert 'githost = "fixture-phase"' in hosted
    config.write_text(hosted)
    git(root, "commit", "-qam", "Select the installed offline phase fixture")
    base = git(root, "rev-parse", "trunk")
    git(root, "switch", "-q", pickup.BRANCH.removeprefix("refs/heads/"))
    git(root, "merge", "-q", "--ff-only", "trunk")
    (root / "checker.py").write_text('print("exact offline verification")\n')
    project = 'name = "hosted-phase-fixture"\nversion = "0.1.0"\n'
    python = 'requires-python = ">=3.13"\n'
    (root / "pyproject.toml").write_text(
        "[project]\n" + project + python + "dependencies = []\n"
    )
    (root / "uv.lock").write_text(
        "version = 1\nrevision = 3\n"
        + python
        + "\n[[package]]\n"
        + project
        + 'source = { virtual = "." }\n'
    )
    git(root, "add", "checker.py", "pyproject.toml", "uv.lock")
    git(
        root, "commit", "-qm", f"[#{pickup.STORY}] Add the offline verification fixture"
    )
    commit = git(root, "rev-parse", "HEAD")
    tree = git(root, "rev-parse", "HEAD^{tree}")

    installation, _ = _active_installation(repo)
    common = repo.common_directory()
    record = common / "phase-scope.json"
    reads = common / "host-reads"
    lease = case.lease
    state = {
        "mode": "exact",
        "story": pickup.STORY,
        "binding": lease.identity,
        "session": lease.session,
        "generation": lease.generation,
        "attempt": lease.attempt,
        "repository": installation.code_repository,
        "ref": "refs/heads/trunk",
        "base": base,
        "tested": {"commit": commit, "tree": tree},
        "check": "pending",
    }
    record.write_text(dumps(state))
    for command in (("test", "prepare"), ("test",)):
        result, status = cli(root, *command, pickup.STORY, *case.scope)
        assert (result["local"], status) == ("completed", 0), result
    tip = repo.tip()
    raw = repo.read_blobs(tip.tree, (pickup.JOURNAL,))[pickup.JOURNAL]
    attempt = current_attempt(fold(raw.splitlines(keepends=True), core_reducers()))
    execution = latest_managed_pre_push(attempt)
    assert execution.outcome == "passed"
    state["candidate"] = execution.candidate.model_dump(mode="json")

    for changes, expected, code, reason in (
        (
            {"mode": "legacy"},
            "unavailable",
            5,
            "Hosted phase capability is unavailable.",
        ),
        (
            {"binding": "foreign-holder"},
            "conflict",
            2,
            "The authenticated hosted phase differs from the requested scope.",
        ),
    ):
        record.write_text(dumps({**state, **changes}))
        result, status = cli(root, "promote", pickup.STORY, *case.scope)
        assert (status, result["local"], result["evidence"]) == (
            code,
            expected,
            [reason],
        )
        assert repo.tip() == tip
        assert not reads.exists()

    record.write_text(dumps(state))
    pending, status = cli(root, "promote", pickup.STORY, *case.scope)
    assert (pending["local"], status) == ("refused", 1), pending
    held = repo.tip()
    assert repo.read_blobs(held.tree, (pickup.JOURNAL,))[pickup.JOURNAL] == raw
    (path,) = git(root, "diff", "--name-only", tip.revision, held.revision).splitlines()
    assert path.startswith(".aitm/operations/")
    receipt = loads(repo.read_blobs(held.tree, (path,))[path])
    (guard,) = receipt["guards"]
    assert receipt["command"]["operation_id"] == pending["operation_id"]
    assert (guard["guard"], guard["ok"], guard["code"]) == (
        "core.dev.review-candidate-current",
        False,
        "unavailable:hosted-verification-pending",
    )
    assert reads.read_text().splitlines() == [commit]

    record.write_text(dumps({**state, "check": "passed"}))
    promoted, status = cli(root, "promote", pickup.STORY, *case.scope)
    assert (promoted["local"], status) == ("completed", 0), promoted
    reviewed = repo.read_blobs(repo.tip().tree, (pickup.JOURNAL,))[pickup.JOURNAL]
    assert reviewed.startswith(raw)
    rows = [loads(line) for line in reviewed[len(raw) :].splitlines()]
    (transition,) = [row for row in rows if row["type"] == "core.state.changed"]
    assert transition["data"]["to"]["state_id"] == "review"
    assert {row["operation_id"] for row in rows} == {promoted["operation_id"]}
    (admission,) = [
        row["data"]["candidate_admission"]
        for row in rows
        if row["type"] == "core.guard.evaluated"
        and "candidate_admission" in row["data"]
    ]
    assert admission["execution_proof"] == execution.proof
    assert admission["candidate"] == state["candidate"]
    assert reads.read_text().splitlines() == [commit, commit]
    assert git(root, "rev-parse", "HEAD") == commit
    assert git(root, "rev-parse", "trunk") == base
    assert not git(root, "remote")
