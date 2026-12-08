"""Validate durable phase attribution from synthetic Endpoint Security events."""

from pathlib import Path

import pytest

from tools.ci.linux_git_observer import ObservationUnavailable, Phase, PhaseLedger
from tools.ci.macos_git_observer import ImageIdentity, observe_starts

CONTROLLER = 10
ROOT = 20
WORKER = 30
GIT = Path("/usr/bin/git")
PAYLOAD = Path("/Applications/Xcode.app/Contents/Developer/usr/bin/git")
PYTHON = Path("/runtime/python")
NODE = "a" * 64
LEDGER = PhaseLedger(
    ROOT,
    (
        Phase(1_000_001, "collection"),
        Phase(1_000_004, "call", NODE),
        Phase(1_000_020, "drain"),
    ),
    0,
)
GIT_IMAGES = {
    GIT: ImageIdentity(1, 10),
    PAYLOAD: ImageIdentity(1, 11),
}
OTHER_IMAGES = {PYTHON: ImageIdentity(1, 20)}


def process(pid, path=PYTHON, inode=20, *, version=1):
    return {
        "audit_token": {"pid": pid, "pidversion": version},
        "executable": {
            "path": str(path),
            "path_truncated": False,
            "stat": {"st_dev": 1, "st_ino": inode},
        },
    }


def event(seq, micros, source, kind, data):
    return {
        "global_seq_num": seq,
        "mach_time": (1_000_000 + micros) * 1000,
        "process": source,
        "event": {kind: data},
    }


def fixture():
    return [
        event(70, 0, process(CONTROLLER), "fork", {"child": process(ROOT)}),
        event(71, 3, process(ROOT), "exec", {"target": process(ROOT, version=2)}),
        event(72, 6, process(ROOT, version=2), "fork", {"child": process(WORKER)}),
        event(73, 10, process(ROOT, version=2), "exit", {"stat": 0}),
        event(
            74,
            23,
            process(WORKER),
            "exec",
            {"target": process(WORKER, GIT, 10, version=2)},
        ),
        event(
            75,
            24,
            process(WORKER, GIT, 10, version=2),
            "exec",
            {"target": process(WORKER, PAYLOAD, 11, version=3)},
        ),
        event(76, 25, process(WORKER, PAYLOAD, 11, version=3), "exit", {"stat": 0}),
    ]


def observe(events, *, other=OTHER_IMAGES):
    return observe_starts(
        events, CONTROLLER, LEDGER, GIT_IMAGES, other, root_images={PYTHON}
    )


def test_macos_observer_charges_late_shim_and_payload_to_originating_phase():
    starts = observe(fixture())
    assert [(entry.executable, entry.phase, entry.node) for entry in starts] == [
        (str(GIT), "call", NODE),
        (str(PAYLOAD), "call", NODE),
    ]
    assert all(entry.after_root_exit for entry in starts)


def test_macos_observer_rejects_sequence_loss_or_live_child():
    original = fixture()
    with pytest.raises(ObservationUnavailable, match="sequence"):
        observe(original[:3] + original[4:])
    with pytest.raises(ObservationUnavailable, match="drain"):
        observe(original[:-1])


def test_macos_observer_rejects_unpinned_images_and_reused_pid_versions():
    wrong_image = fixture()
    wrong_image[4]["event"]["exec"]["target"] = process(WORKER, GIT, 100)
    with pytest.raises(ObservationUnavailable, match="identity"):
        observe(wrong_image)
    wrong_pid = fixture()
    wrong_pid[-1]["process"]["audit_token"]["pidversion"] = 2
    with pytest.raises(ObservationUnavailable, match="drain|identity"):
        observe(wrong_pid)


def test_macos_observer_rejects_hidden_fork_and_missing_root_exec():
    observed = fixture()
    unknown = process(40, GIT, 10)
    unknown["parent_audit_token"] = process(ROOT, version=2)["audit_token"]
    observed.insert(3, event(73, 9, unknown, "exec", {"target": unknown}))
    for row in observed[4:]:
        row["global_seq_num"] += 1
    with pytest.raises(ObservationUnavailable, match="untracked owned"):
        observe(observed)
    root_fork = fixture()[0]
    root_exit = event(71, 10, process(ROOT), "exit", {"stat": 0})
    with pytest.raises(ObservationUnavailable, match="root exec"):
        observe([root_fork, root_exit])


def test_macos_observer_accepts_unrelated_kernel_parent_sentinel():
    observed = fixture()
    unrelated = process(1)
    unrelated["parent_audit_token"] = {"pid": 0, "pidversion": 0}
    observed.insert(3, event(73, 9, unrelated, "fork", {"child": process(40)}))
    for row in observed[4:]:
        row["global_seq_num"] += 1
    assert observe(observed) == observe(fixture())
