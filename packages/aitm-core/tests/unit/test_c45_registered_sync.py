from pathlib import Path
from types import SimpleNamespace

from aitm_core.models.attempts import BindingPurpose
from aitm_core.models.binding import StoryRef
from aitm_core.models.common import LocalOutcome
from aitm_core.store import sync


def test_registered_write_fence_preserves_ordinary_sync_without_reading_git():
    binding = SimpleNamespace(
        purpose=BindingPurpose.IMPLEMENTATION, scope=StoryRef(story=16)
    )
    assert (
        sync._registered_write_denial(None, binding, None, {"ordinary": b"new"}) is None
    )


def test_registered_write_fence_refuses_replacing_or_removing_exact_artifact(
    monkeypatch,
):
    path = ".aitm/stories/000/16/attachments/artifact.md"
    old = b"registered"
    snapshot = SimpleNamespace(tree="tree")
    binding = SimpleNamespace(
        purpose=BindingPurpose.DELIVERABLE, scope=StoryRef(story=16)
    )
    record = SimpleNamespace(
        attempt="active", path=path, raw_digest=sync.digest(old), deliverable_id="id"
    )
    state = SimpleNamespace(
        domains={
            "lifecycle": SimpleNamespace(kind="spike", deliverables={"id": record}),
            "evidence": SimpleNamespace(
                deliverable_registration_events={"id": ("event",)}
            ),
        }
    )
    repo = SimpleNamespace(
        ref="refs/heads/records",
        root=Path("/unused"),
        read_blobs=lambda _, names: {name: old for name in names},
        has_regular_blob=lambda *_: True,
    )
    workspace = SimpleNamespace(
        repo=repo,
        installation=SimpleNamespace(store=SimpleNamespace(store_uuid="anchor")),
    )
    monkeypatch.setattr(sync, "fold", lambda *_: state)
    monkeypatch.setattr(
        sync,
        "current_attempt",
        lambda _: SimpleNamespace(
            started=SimpleNamespace(attempt="active"),
            closed=False,
        ),
    )
    monkeypatch.setattr(sync, "qualify_deliverable_holder", lambda *_args, **_kw: True)
    assert (
        sync._registered_write_denial(workspace, binding, snapshot, {path: old}) is None
    )
    assert (
        sync._registered_write_denial(
            workspace, binding, snapshot, {"unrelated": b"ok"}
        )
        is None
    )
    for proposed in (b"replacement", None):
        assert sync._registered_write_denial(
            workspace, binding, snapshot, {path: proposed}
        ) == (
            LocalOutcome.REFUSED,
            "deliverable-registration-immutable",
        )
