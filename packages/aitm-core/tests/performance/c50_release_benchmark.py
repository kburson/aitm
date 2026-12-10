"""One-time release benchmark, collected only when explicitly selected."""

from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from json import dumps, loads
from time import monotonic

from aitm_core.models.operations import story_event_path
from aitm_core.store.git_backend import _record_path
from tests.integration.test_c08 import PLANNING, PLANNING_REMOTE, git
from tests.integration.test_c61 import _write
from tests.integration.test_core_walk import _isolated_git
from tests.integration.test_shared_store import (
    _bind,
    _completed,
    _log,
    _pair,
    _path,
    _read,
    _tip,
)
from tests.support.shared_store import SharedStoreFixture


def _body(story, count):
    return "".join(f"{story}-{i}\n" for i in range(1, count + 1)).encode()


def _launch(worker, args, barrier):
    barrier.pause()
    result = _completed(worker.local, "sync", *args)
    assert result["publication"] == "verified", result
    return result["operation_id"]


def _race(pool, fixture, pair, bindings, count):
    barriers = [fixture.barrier(f"{story}-{count}") for story in bindings]
    jobs = []
    for worker, (story, args), barrier in zip(
        pair, bindings.items(), barriers, strict=True
    ):
        _write(worker.local / _path(story), _body(story, count))
        jobs.append(pool.submit(_launch, worker, args, barrier))
    try:
        for barrier in barriers:
            barrier.wait_until_paused()
    finally:
        for barrier in barriers:
            barrier.release()
    return tuple(job.result() for job in jobs)


def _run_scale_trial(root, fixture, *, rounds):
    participants = range(16, 24)
    pair = _pair(root, {story_event_path(n): _log(n) for n in participants})
    bindings = {n: _bind(pair[n % 2], n) for n in participants}
    operations = []
    with ThreadPoolExecutor(max_workers=2) as pool:
        for count in range(1, rounds + 1):
            for n in range(16, 24, 2):
                writers = {story: bindings[story] for story in (n, n + 1)}
                operations.extend(_race(pool, fixture, pair, writers, count))
    left, right = pair
    tip = _tip(left)
    git(right.local, "fetch", "-q", PLANNING_REMOTE, PLANNING)
    paths = [_path(n) for n in participants]
    records = [_record_path(identity) for identity in operations]
    data = _read(right, tip, *paths, *records)
    for path, identity in zip(records, operations, strict=True):
        command = loads(data[path])["command"]
        assert command["operation_id"] == identity and command["local"] == "completed"
    return tip, tuple(operations), {story: data[_path(story)] for story in participants}


def test_c50_release_benchmark(tmp_path, monkeypatch):
    _isolated_git(monkeypatch)
    start = monotonic()
    with SharedStoreFixture.create(
        tmp_path, tmp_path / "schedule-failure.json"
    ) as fixture:
        tip, operations, bodies = _run_scale_trial(
            tmp_path / "writers", fixture, rounds=50
        )
    assert len(operations) == len(set(operations)) == 400
    assert bodies == {story: _body(story, 50) for story in range(16, 24)}
    receipt = {
        "elapsed_seconds": monotonic() - start,
        "shared_tip": tip,
        "published_operation_ids": operations,
        "retained_body_sha256": {
            story: sha256(body).hexdigest() for story, body in bodies.items()
        },
    }
    (tmp_path / "c50-release-result.json").write_text(dumps(receipt, indent=2) + "\n")
