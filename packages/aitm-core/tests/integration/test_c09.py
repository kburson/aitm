"""Shared setup for remaining legacy Git integration consumers."""

from dataclasses import replace
from json import dumps

from aitm_core.store.objects import Repository
from tests.integration.test_c08 import (
    CODE_REMOTE,
    PLANNING,
    PLANNING_REMOTE,
    git,
    identify,
)
from tests.integration.test_c08 import topology as topology


def describe_args(topology, scratch, story=16):
    scratch.mkdir(exist_ok=True)
    installation = topology.policy.installation
    anchor_file = scratch / "anchor.json"
    anchor_file.write_text(installation.store.model_dump_json())
    descriptor = scratch / "installation.json"
    descriptor.write_text(
        dumps(
            {
                "code_repository": installation.code_repository,
                "planning_repository": installation.planning_repository,
                "bootstrap_source": installation.bootstrap_source,
                "issuer": installation.issuer.model_dump(),
                "code_remote": installation.code_remote,
                "code_remote_ref": installation.code_remote_ref,
            }
        )
    )
    scope = scratch / "scope.md"
    scope.write_text("Describe the pinned planning store.\n")
    return (
        str(story),
        "--title",
        "Read the store",
        "--as",
        "operator",
        "--want",
        "immutable evidence",
        "--so-that",
        "I can verify it",
        "--scope-file",
        str(scope),
        "--anchor",
        str(anchor_file),
        "--installation",
        str(descriptor),
    )


def cloned(topology, scratch):
    local = scratch / "second"
    git(
        scratch,
        "clone",
        "-q",
        "-b",
        "trunk",
        git(topology.local, "remote", "get-url", CODE_REMOTE),
        str(local),
    )
    identify(local)
    git(local, "remote", "rename", "origin", CODE_REMOTE)
    route = git(topology.local, "remote", "get-url", PLANNING_REMOTE)
    git(local, "remote", "add", PLANNING_REMOTE, route)
    git(local, "fetch", "-q", PLANNING_REMOTE, PLANNING)
    git(local, "update-ref", PLANNING, git(local, "rev-parse", "FETCH_HEAD"))
    installation = replace(
        topology.policy.installation, repository=Repository(local, PLANNING)
    )
    return replace(
        topology,
        local=local,
        policy=replace(topology.policy, installation=installation),
    )
