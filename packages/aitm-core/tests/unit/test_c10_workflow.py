"""Exercise exact forward repair across divergent seeded planning refs."""

from json import loads

from aitm_core.models.common import LocalOutcome
from aitm_core.services import refresh
from aitm_core.store.repair import plan_repair
from aitm_core.store.validation import validate_history
from tests.support.c07 import DEFAULT, PLANNING
from tests.support.history_reader import anchor_inputs
from tests.support.history_reader import topology as topology
from tests.support.replay import replay_commands as replay_commands


def test_maximal_prefix_is_independently_recomputed(
    topology, tmp_path, replay_commands
):
    installation = topology.policy.installation
    repo = installation.repository
    path = ".aitm/README.md"
    prior = topology.advance_planning(path, b"previously observed\n")
    assert refresh(installation).planning.observed_commit == prior
    unpublished = repo.create_commit(
        repo.tip(), {path: b"unpublished\n"}, "local-draft"
    )
    assert repo.compare_and_swap(unpublished.revision, prior)
    maximal = topology.advance_planning(path, b"new maximal valid content\n")
    bad = topology.advance_planning("outside.txt", b"invalid tail\n")

    assert repo.parent(unpublished) == prior
    assert repo.parents[maximal] == prior and repo.parents[bad] == maximal
    assert unpublished.revision not in tuple(repo._lineage(bad))
    assert (
        topology.writer() == unpublished.revision and topology.shared[PLANNING] == bad
    )
    cli = replay_commands.cli
    options = anchor_inputs(tmp_path / "repair", installation)
    stale = cli(topology.local, "planning", "repair", *options, "--expected-tip", prior)
    assert stale["local"] == "conflict", stale
    assert topology.writer() == unpublished.revision
    assert topology.shared[PLANNING] == bad

    repo.stop_push = True
    pending = cli(topology.local, "planning", "repair", *options, "--expected-tip", bad)
    assert (pending["local"], pending["publication"]) == ("completed", "pending")
    prepared = repo.tip()
    assert repo.parent(prepared) == bad
    assert topology.shared[PLANNING] == bad
    assert repo.refs[pending["recovery"]] == unpublished.revision
    recovery_namespace = pending["recovery"].rsplit("/", 1)[0]
    later_recovery = f"{recovery_namespace}/zz-later-entry"
    repo.refs[later_recovery] = maximal

    repo.stop_push = False
    observed = cli(
        topology.local, "planning", "repair", *options, "--expected-tip", bad
    )
    assert (observed["local"], observed["publication"]) == ("completed", "verified")
    assert observed["operation_id"] == pending["operation_id"]
    assert observed["recovery"] == pending["recovery"]
    new = repo.tip()
    assert (
        repo.send_attempts
        == [(f"--force-with-lease={PLANNING}:{bad}", f"{new.revision}:{PLANNING}")] * 2
    )
    assert new == prepared
    assert repo.parent(new) == bad
    assert repo.read_blobs(new.tree, (path, "outside.txt")) == {
        path: b"new maximal valid content\n",
        "outside.txt": None,
    }
    assert repo.refs[observed["recovery"]] == unpublished.revision
    assert repo.refs[later_recovery] == maximal
    assert topology.shared[PLANNING] == new.revision

    fresh = topology.restart(tmp_path / "cold-reader", replay_commands)
    assert fresh.writer() == repo.genesis.revision
    assert new.revision not in fresh.repo.available
    validated = cli(
        fresh.local,
        "planning",
        "validate",
        "--refresh",
        *anchor_inputs(tmp_path / "fresh", fresh.policy.installation),
    )
    assert validated["local"] == "completed", validated
    assert fresh.writer() == new.revision

    (receipt_path,) = (
        name for name in repo.trees[new.tree] if name.startswith(".aitm/repairs/")
    )
    receipt = repo.read_blobs(new.tree, (receipt_path,))[receipt_path]
    parsed = loads(receipt)
    assert parsed["valid_prefix"]["commit"] == maximal
    assert parsed["paths"] == ["outside.txt"]

    for winner, proof in (
        (prior, receipt),
        (maximal, receipt.replace(maximal.encode(), prior.encode())),
    ):
        alternate = repo.create_commit(
            repo.read_tree(winner), {receipt_path: proof}, "forged"
        )
        forged = (
            repo._git(
                "commit-tree",
                alternate.tree,
                "-p",
                bad,
                "-m",
                "Forged restoration",
            )
            .strip()
            .decode()
        )
        response = validate_history(installation.store, forged, repository=repo)
        assert response.outcome == LocalOutcome.INTEGRITY_ERROR
        assert response.first_invalid == bad

    next_plan = plan_repair(installation.store, forged, repository=repo)
    next_restored = repo.create_commit(
        next_plan.valid_prefix,
        {next_plan.receipt_path: next_plan.receipt},
        next_plan.operation_id,
    )
    extends_forgery = (
        repo._git(
            "commit-tree",
            next_restored.tree,
            "-p",
            forged,
            "-m",
            "Correct forward restoration after forged receipt",
        )
        .strip()
        .decode()
    )
    independently_verified = validate_history(
        installation.store, extends_forgery, repository=repo
    )
    assert independently_verified.outcome == LocalOutcome.COMPLETED, (
        independently_verified
    )

    wrong_ancestry = validate_history(
        installation.store, repo.refs[DEFAULT], repository=repo
    )
    assert wrong_ancestry.outcome == LocalOutcome.INTEGRITY_ERROR
    assert wrong_ancestry.reason == "code-ancestry"
