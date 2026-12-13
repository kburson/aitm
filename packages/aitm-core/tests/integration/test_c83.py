"""Bootstrap provenance survives real shared Git publication and an ambiguous send."""

from pathlib import PurePosixPath

from aitm_core.managed.incarnations import ManagedAuthority, _slot_root
from aitm_core.managed.provision import ProvisioningService, ProvisionRequest
from tests.integration.test_c08 import git
from tests.integration.test_c08 import topology as topology
from tests.support.c07 import PLANNING
from tests.unit.test_c81 import CUSTODY
from tests.unit.test_c82 import PATH, TARGET, graduation
from tests.unit.test_c83 import DEFAULT, Host


def test_bootstrap_is_published_at_the_shared_boundary_before_the_branch_send(topology):
    topology.advance_planning(PATH, graduation(TARGET))
    tree = git(topology.local, "rev-parse", f"{topology.old_code}^{{tree}}")
    bootstrap = git(
        topology.local,
        "commit-tree",
        tree,
        "-p",
        topology.old_code,
        "-m",
        "Content-free managed draft bootstrap",
    )
    incarnation = DEFAULT.model_copy(
        update={
            "target_base": topology.old_code,
            "source_head": bootstrap,
        }
    )
    host = Host()
    host.mode = "ahead-only"
    host.lost = {"branch"}
    installation = topology.policy.installation
    managed = ManagedAuthority(installation, lambda *_: True)
    service = ProvisioningService(managed, host, lambda *_: True)
    original = host.send

    def send(resource, claim):
        git(topology.planning, "fetch", "-q", "origin")
        ref = f"refs/remotes/origin/{PLANNING.removeprefix('refs/heads/')}"
        root = (PurePosixPath(PATH).parent / "evidence/provisioning").as_posix()
        files = git(topology.planning, "ls-tree", "-r", "--name-only", ref, root)
        (manifest,) = files.splitlines()
        document = git(topology.planning, "show", f"{ref}:{manifest}")
        assert (
            bootstrap in document and tree in document and topology.old_code in document
        )
        assert (
            git(topology.planning, "show", f"{ref}:{PATH}")
            == graduation(TARGET).decode().strip()
        )
        claim_paths = git(
            topology.planning,
            "ls-tree",
            "-r",
            "--name-only",
            ref,
            _slot_root(resource.key),
        )
        claim_path = max(claim_paths.splitlines())
        assert claim.dispatch in git(topology.planning, "show", f"{ref}:{claim_path}")
        original(resource, claim)

    host.send = send
    result = service.provision(
        ProvisionRequest(incarnation, CUSTODY, bootstrap=bootstrap)
    )
    assert result.status == "pending" and "acknowledgement" in result.reason
    assert [effect for effect, _ in host.transmissions] == ["branch"]
    record = managed.read(incarnation.key)
    assert record.branch.state == "sent" and record.draft is None
