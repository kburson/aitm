"""Expected-head publication of independently reconciled delivery evidence."""

from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from .delivery_capture import DeliveryRecorder, DeliveryScope, _scope, verify_bundle
from .pinned_publication import _validate_tree
from .session_publication import (
    _MAX_PUSHES,
    GitReceiptPublisher,
    PublicationHold,
    _PlanningTree,
)


def _artifact_path(scope: DeliveryScope) -> str:
    return (
        f".aitm/stories/{scope.story // 100:03d}/{scope.story}/attachments/delivery/"
        f"{scope.project}-{scope.cycle}.json"
    )


def publish_delivery(
    recorder: DeliveryRecorder,
    scope: DeliveryScope,
    repository: Path,
    authorized_remote: str,
    *,
    child_checkpoints=(),
) -> tuple[str, str]:
    """Publish exactly one immutable bundle and return path and verified tip."""
    child_checkpoints = tuple(child_checkpoints)
    checkpoint = recorder.checkpoint(scope)
    bundle = recorder.bundle(scope)
    verify_bundle(bundle, checkpoint, child_checkpoints)
    path = _artifact_path(scope)
    children = [_scope(mark["scope"]) for mark in child_checkpoints]
    git = GitReceiptPublisher(repository)
    fetch_ref = f"refs/aitm/pinned-report-publication/{uuid4().hex}"
    try:
        with TemporaryDirectory(prefix="aitm-delivery-publication-") as directory:
            index = Path(directory) / "index"
            for attempt in range(_MAX_PUSHES + 1):
                tip = git.fetch_report_tip(authorized_remote, fetch_ref)
                if tip is None:
                    continue
                tree = _PlanningTree(repository, tip, git=git)
                _validate_tree(tree, scope.story, path)
                for child in children:
                    child_entry = tree.entry(_artifact_path(child))
                    if (
                        child_entry is None
                        or child_entry[0] != b"100644"
                        or tree.blob(child_entry[1]) != recorder.bundle(child)
                    ):
                        raise PublicationHold(
                            "epic child artifact is missing or differs at planning tip"
                        )
                if (entry := tree.entry(path)) is not None:
                    if entry[0] != b"100644" or tree.blob(entry[1]) != bundle:
                        raise PublicationHold("conflicting immutable delivery artifact")
                    return path, tip
                if git.recent_path_commits(tip, path):
                    raise PublicationHold("delivery artifact was removed from planning")
                if attempt != _MAX_PUSHES:
                    candidate = git.stage_delivery(index, tip, path, bundle)
                    git.push_report(authorized_remote, candidate)
        raise PublicationHold("delivery publication remains unverified")
    finally:
        git.remove_report_fetch_ref(fetch_ref)
