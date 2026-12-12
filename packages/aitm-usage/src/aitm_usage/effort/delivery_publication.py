"""Expected-head publication of independently reconciled delivery evidence."""

import json
from collections.abc import Mapping
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from uuid import uuid4

from ..types import _unique_fields
from .delivery_capture import (
    MAX_BUNDLE,
    DeliveryRecorder,
    DeliveryScope,
    _scope,
    verify_bundle,
)
from .pinned_publication import (
    _artifact_commit,
    _require_ancestor,
    _require_bytes,
    _validate_tree,
)
from .session_publication import (
    _MAX_PUSHES,
    GitReceiptPublisher,
    PublicationHold,
    _PlanningTree,
)


def _native_story_root(scope: DeliveryScope) -> str:
    return f".aitm/stories/{scope.story // 100:03d}/{scope.story}"


def _artifact_path(scope: DeliveryScope) -> str:
    return (
        f"{_native_story_root(scope)}/attachments/delivery/"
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
    children = {}
    for mark in child_checkpoints:
        child = _scope(mark["scope"])
        child_bundle = recorder.bundle(child)
        verify_bundle(child_bundle, mark, recorder.child_checkpoints(child))
        children[_artifact_path(child)] = child_bundle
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
                for child_path, child_bundle in children.items():
                    child_entry = tree.entry(child_path)
                    if (
                        child_entry is None
                        or child_entry[0] != b"100644"
                        or tree.blob(child_entry[1]) != child_bundle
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
                    candidate = git.stage_delivery(index, tip, {path: bundle})
                    git.push_report(authorized_remote, candidate)
        raise PublicationHold("delivery publication remains unverified")
    finally:
        git.remove_report_fetch_ref(fetch_ref)


def _validate_native_tree(tree: _PlanningTree, scope: DeliveryScope, path: str) -> None:
    for parent in PurePosixPath(path).parents:
        if parent != PurePosixPath("."):
            entry = tree.entry(parent.as_posix())
            if entry is not None and entry[0] != b"040000":
                raise PublicationHold(
                    "Native delivery requires normal story directories"
                )
    story = tree.entry(f"{_native_story_root(scope)}/story.md")
    if story is not None and story[0] == b"100644":
        start, _, rest = tree.blob(story[1]).partition(b"\n")
        header, separator, _ = rest.partition(b"\n---\n")
        if start == b"---" and separator:
            try:
                metadata = json.loads(header, object_pairs_hook=_unique_fields)
            except (ValueError, RecursionError) as error:
                raise PublicationHold(
                    "Native story catalogue has invalid JSON frontmatter"
                ) from error
            if (
                type(metadata) is dict
                and metadata.get("schema") == "aitm.story/v1"
                and type(metadata.get("id")) is int
                and metadata["id"] == scope.story
            ):
                return
    raise PublicationHold("Native planning story does not match the delivery scope")


def publish_delivery_qualification(
    scope: DeliveryScope,
    repository: Path,
    authorized_remote: str,
    *,
    expected_head: str,
    terminal_commit: str,
    source_blobs: Mapping[str, bytes],
    bundle: bytes,
    qualification: bytes,
) -> tuple[str, str]:
    """Publish both exact artifacts against the caller's verified planning head."""
    if (
        not bundle
        or not qualification
        or max(len(bundle), len(qualification)) > MAX_BUNDLE
    ):
        raise PublicationHold("Delivery qualification artifacts exceed the size limit.")
    bundle_path = _artifact_path(scope)
    path = f"{bundle_path.removesuffix('.json')}-qualification.json"
    if not source_blobs.get(f"{_native_story_root(scope)}/events.jsonl"):
        raise PublicationHold(
            "Expected the independently verified native story journal"
        )
    git = GitReceiptPublisher(repository)
    endpoint = git.native_planning_endpoint(authorized_remote)
    fetch_ref = f"refs/aitm/pinned-report-publication/{uuid4().hex}"
    try:
        with TemporaryDirectory(prefix="aitm-delivery-qualification-") as directory:
            index = Path(directory) / "index"
            for attempt in range(_MAX_PUSHES + 1):
                tip = git.fetch_native_planning_tip(
                    authorized_remote, endpoint, fetch_ref
                )
                if tip is None:
                    continue
                _require_ancestor(git, expected_head, tip)
                _require_ancestor(git, terminal_commit, expected_head)
                tree = _PlanningTree(repository, tip, git=git)
                _validate_native_tree(tree, scope, path)
                for source_path, expected in source_blobs.items():
                    _require_bytes(
                        tree,
                        source_path,
                        expected,
                        "Verified native source changed before publication.",
                    )
                files = {}
                for artifact_path, data in (
                    (bundle_path, bundle),
                    (path, qualification),
                ):
                    present = tree.entry(artifact_path) is not None
                    if present:
                        _require_bytes(
                            tree,
                            artifact_path,
                            data,
                            "Refused conflicting immutable delivery artifact.",
                        )
                    else:
                        files[artifact_path] = data
                    origin = _artifact_commit(tree, artifact_path, present=present)
                    if artifact_path == path:
                        receipt_origin = origin
                if receipt_origin is not None:
                    if files or not git.has_exact_parent(receipt_origin, expected_head):
                        raise PublicationHold(
                            "Delivery qualification lacks exact expected-head publication custody."
                        )
                    origin = _PlanningTree(repository, receipt_origin, git=git)
                    _require_bytes(
                        origin,
                        bundle_path,
                        bundle,
                        "Qualified bundle bytes differ at publication origin.",
                    )
                    _require_bytes(
                        origin,
                        path,
                        qualification,
                        "Qualification bytes differ at publication origin.",
                    )
                    return path, receipt_origin
                if tip != expected_head:
                    raise PublicationHold(
                        "Verified planning head changed before qualification publication."
                    )
                if attempt < _MAX_PUSHES:
                    candidate = git.stage_delivery(index, tip, files)
                    try:
                        git.push_native_planning(authorized_remote, endpoint, candidate)
                    except TimeoutError:
                        continue
        raise PublicationHold("Delivery qualification publication remains unverified.")
    finally:
        git.remove_report_fetch_ref(fetch_ref)
