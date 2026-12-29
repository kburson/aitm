"""Pinned design applicability for defect planning and correction holds."""

from pathlib import PurePosixPath

from aitm_core.models.lifecycle import LifecycleState
from aitm_core.models.operations import story_event_path
from aitm_core.store.backend import Backend, Snapshot


def design_directory(story: int) -> str:
    return str(PurePosixPath(story_event_path(story)).parent / "design")


def defect_hold(
    story: LifecycleState,
    *,
    artifact: bool,
    recording: bool = False,
    correction: bool = False,
) -> str | None:
    if story.kind != "defect":
        return None
    if "design" in story.accepted_documents:
        return (
            "Defect design approval is forbidden. Invalidate it through Design rework."
        )
    if artifact:
        return (
            "Remove the defect design artifact. Reference the affected story instead."
        )
    if not recording and not story.design_exemption:
        return (
            "Missing defect reason. Run aitm design exempt with the planning binding."
        )
    if correction:
        return "Correction unavailable until linked investigation findings can be verified."
    return None


def pinned_hold(
    backend: Backend,
    snapshot: Snapshot,
    story: LifecycleState,
    *,
    recording: bool = False,
    correction: bool = False,
) -> str | None:
    if story.kind != "defect":
        return None
    present = getattr(backend, "has_directory", None)
    if not callable(present):
        return "Design inventory unavailable. Use a pinned planning store."
    return defect_hold(
        story,
        artifact=present(snapshot, design_directory(story.story_id)),
        recording=recording,
        correction=correction,
    )
