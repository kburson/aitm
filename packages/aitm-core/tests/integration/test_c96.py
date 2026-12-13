"""The Plan resource association is visible on the shared planning repository."""

from aitm_core.services import preflight_policy
from tests.integration.test_c08 import CODE_REMOTE, commit_file, git
from tests.integration.test_c08 import topology as topology
from tests.support.c07 import DEFAULT, PLANNING, WORKFLOW
from tests.unit.test_c83 import Host
from tests.unit.test_c96 import (
    FLOW,
    OWNER_PATH,
    PARENT_RESOURCE,
    aggregate_files,
    issued_files,
    prepare,
    service,
)


def publish(topology, files):
    for path, raw in files.items():
        file = topology.planning / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(raw)
    git(topology.planning, "add", "--", *files)
    git(topology.planning, "commit", "-qm", "Seed accepted Plan inputs")
    git(topology.planning, "push", "-q", "origin", f"HEAD:{PLANNING}")


def test_plan_supported_association_is_published_without_lifecycle_writes(topology):
    code = commit_file(topology.local, WORKFLOW, FLOW)
    git(topology.local, "push", "-q", CODE_REMOTE, f"{DEFAULT}:{DEFAULT}")
    installation = topology.policy.installation
    prepared = preflight_policy(installation)
    policy = prepared.policy.source.digest
    files = aggregate_files(policy)
    publish(topology, files)
    before = preflight_policy(installation).views.planning.observed_commit
    snapshot = installation.repository.read_tree(before)
    plan, issuance = issued_files(installation, files, snapshot, policy)
    publish(topology, issuance)

    host = Host()
    host.lost = {"branch"}
    resource = PARENT_RESOURCE.model_copy(
        update={"source_head": code, "target_base": code}
    )
    first = prepare(service(installation, host), plan, resource)
    assert first.status == "pending", first.reason
    verified = prepare(service(installation, host), plan, resource)
    assert verified.status == "verified", verified.reason
    assert [effect for effect, _ in host.transmissions] == ["branch", "draft"]

    git(topology.planning, "fetch", "-q", "origin")
    ref = f"refs/remotes/origin/{PLANNING.removeprefix('refs/heads/')}"
    assert (
        git(topology.planning, "show", f"{ref}:{OWNER_PATH}")
        == files[OWNER_PATH].decode().strip()
    )
    for path in verified.evidence:
        assert resource.identity in git(topology.planning, "show", f"{ref}:{path}")
    assert prepare(service(installation, host), plan, resource) == verified
