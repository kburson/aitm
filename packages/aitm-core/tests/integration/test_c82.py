"""A target backfill crosses the ordinary shared-store publication boundary."""

from aitm_core.events import core_reducers, fold
from aitm_core.models.common import LocalOutcome, PublicationOutcome
from aitm_core.store.publication import Publisher
from tests.support.pickup import no_processes as no_processes
from tests.unit.test_c20_workflow import boundary as boundary
from tests.unit.test_c82 import (
    PATH,
    TARGET,
    graduation,
    observation,
    request,
    run,
    seed,
)


def test_older_graduation_target_is_published_once_and_replayed_cold(
    boundary, monkeypatch, no_processes
):
    repo = seed(boundary)
    candidate = request()
    before = repo.shared

    def no_publication(*_):
        raise OSError("planning transport unavailable")

    with monkeypatch.context() as offline:
        offline.setattr(Publisher, "_push", no_publication)
        pending = run(boundary.sender.installation, candidate, observed=observation())
    assert (pending.local, pending.publication) == (
        LocalOutcome.COMPLETED,
        PublicationOutcome.PENDING,
    )
    assert repo.shared == before
    denied = run(boundary.sender.installation, candidate, authorized=False)
    assert denied.local == LocalOutcome.REFUSED and repo.shared == before

    # Cold retry on the same clone also works when shared planning advanced
    # independently, provided every original read precondition is still current.
    repo.shared = repo.create_commit(
        before, {".aitm/README.md": b"Unrelated planning update.\n"}, "competing-work"
    )
    independent = repo.shared.revision

    new_observation = observation(commit="c" * 40).model_copy(
        update={"evidence": ("fixture:new-observation",)}
    )
    result = run(boundary.sender.installation, candidate, observed=new_observation)
    assert (result.local, result.publication) == (
        LocalOutcome.COMPLETED,
        PublicationOutcome.VERIFIED,
    )
    cold = boundary.cold().installation
    replay = run(cold, candidate)
    assert (replay.local, replay.publication) == (
        LocalOutcome.COMPLETED,
        PublicationOutcome.VERIFIED,
    )
    snapshot = repo.read_tree(repo.shared.revision)
    assert repo.is_ancestor(independent, snapshot.revision) is True
    raw = repo.read_blobs(snapshot.tree, (PATH,))[PATH]
    assert raw.startswith(graduation())
    assert len(raw.splitlines()) == 2
    life = fold(raw.splitlines(keepends=True), core_reducers()).domains["lifecycle"]
    assert life.graduation.delivery_target is None and life.delivery_target == TARGET
    assert life.target_backfill.observed_commit == "a" * 40
    assert life.target_backfill.evidence == ("fixture:exact-target",)
