"""Exercise installed review backfill against seeded Git responses."""

import json
from datetime import UTC, datetime
from types import SimpleNamespace

from aitm_core.cli import review_turns
from aitm_core.events import core_reducers, fold
from aitm_core.reviews import patches
from tests.support.c07 import PLANNING
from tests.support.c26 import PatchProcess
from tests.support.workspace_publication import (
    workspace_publication as workspace_publication,
)
from tests.unit.test_c15 import EVENTS, graduated
from tests.unit.test_c24 import digest

DOC = ".aitm/stories/000/16/plan/current.md"
FUR = b'---\n{"schema":"aitm.doc/v1","story":16,"role":"plan","title":"Capsule"}\n---\nReview this plan.\n'


def _bundle(folder):
    folder.mkdir()
    digest_value = digest(FUR)
    identity = f"level: sar\nstory: 16\nartifact_path: {DOC}\n"
    manifest = (
        f"---\nschema: aitm.review-manifest/v0\n{identity}"
        f"base_digest: {digest_value}\nfinal_digest: {digest_value}\n"
        "rounds: 1\noutcome: exhausted\nauthority_assurance: declared-manual\n---\n"
    )
    (folder / "review-manifest.md").write_text(manifest)
    end = datetime.now(UTC).isoformat()
    for role in ("reviewer", "author"):
        patch = "patch: patch-001.diff\n" if role == "author" else ""
        decision = "## Decision\n\naccepted\n" if role == "reviewer" else ""
        response = (
            f"---\nschema: aitm.review-response/v0\n{identity}"
            f"role: {role}\nround: 1\nartifact_digest: {digest_value}\n"
            f"{role}_session: fixture\nsession_identity_kind: recorded-session\n"
            f"submitted_at: {end}\nagent: {{host: fixture, provider: fixture, model_id: fixture, effort: high}}\n"
            f"{patch}---\n{decision}"
        )
        (folder / f"{role}-response-1.md").write_text(response)
    base = (
        f"diff --git a/{DOC} b/{DOC}\nnew file mode 100644\n--- /dev/null\n+++ b/{DOC}\n"
        f"@@ -0,0 +1,{len(FUR.splitlines())} @@\n"
    ).encode() + b"".join(b"+" + line for line in FUR.splitlines(keepends=True))
    (folder / "patch-000.diff").write_bytes(base)
    (folder / "patch-001.diff").write_bytes(b"")


def test_live_backfill_same_fact(publication_workspace, tmp_path, monkeypatch):
    fixture = publication_workspace({EVENTS: graduated()})
    repo = fixture.repo
    scratch = tmp_path / "review-input"
    scratch.mkdir()
    options = (
        "--anchor",
        str(fixture.anchor),
        "--installation",
        str(fixture.descriptor),
    )
    process = PatchProcess(repo.root)

    def select_repo(path, ref):
        assert path == repo.root and ref == PLANNING
        return repo

    def load_installation(selected, anchor, descriptor):
        assert selected is repo and anchor == fixture.installation.store
        assert descriptor == fixture.descriptor
        return fixture.installation

    monkeypatch.setattr(review_turns, "Repository", select_repo)
    monkeypatch.setattr(review_turns, "load_installation", load_installation)
    monkeypatch.setattr(patches, "subprocess", SimpleNamespace(run=process.run))

    def invoke(command, *fields):
        return fixture.cli(repo.root, "review", command, *fields, *options)

    def read_evidence():
        events = repo.read_blobs(repo.tip().tree, (EVENTS,))[EVENTS]
        return fold(events.splitlines(keepends=True), core_reducers()).domains[
            "evidence"
        ]

    fur = repo.root / DOC
    fur.parent.mkdir(parents=True, exist_ok=True)
    fur.write_bytes(FUR)

    opened = invoke("open", "--story", "16", "--doc", DOC, "--level", "sar")
    assert opened["local"] == "completed", opened["evidence"]
    state = read_evidence()
    record_id, initial = next(iter(state.document_reviews.items()))
    assert initial.opening is not None and initial.turns == {}
    assert initial.completion is None
    assert fur.read_bytes() == FUR

    folder = scratch / "bundle"
    _bundle(folder)
    patch = (folder / "patch-000.diff").read_bytes()
    process.register(patch, DOC, None, FUR)
    mapping = scratch / "mapping.json"
    mapping.write_text(
        json.dumps(
            {
                "evidence": "fixture participant registry",
                "bindings": [
                    {
                        "participant": {
                            "namespace": "recorded-session",
                            "session": "fixture",
                            "provider": "fixture",
                        },
                        "session_id": "fixture",
                        "provider_family": "fixture",
                    }
                ],
            }
        )
    )
    late = folder / "ahead-of-predecessor.md"
    response = folder / "reviewer-response-1.md"
    late.write_bytes(response.read_bytes().replace(b"round: 1", b"round: 2"))
    ahead = invoke("turn", "--record", record_id, "--response", str(late))
    assert ahead["local"] == "conflict", ahead
    source = response.read_bytes()
    response.write_bytes(
        source.replace(digest(FUR).encode(), digest(b"different").encode())
    )
    misplaced = invoke("turn", "--record", record_id, "--response", str(response))
    assert misplaced["local"] == "conflict", misplaced
    response.write_bytes(
        source.replace(b"role: reviewer", b"role: reviewer\npatch: patch-001.diff")
    )
    patched = invoke("turn", "--record", record_id, "--response", str(response))
    assert patched["local"] == "integrity-error", patched
    response.write_bytes(source)
    turn = invoke("turn", "--record", record_id, "--response", str(response))
    assert turn["local"] == "completed", turn
    prior = read_evidence().document_reviews[record_id].turns[(1, "reviewer")]
    first_bytes = response.read_bytes()
    response.write_bytes(first_bytes + b"\nChanged evidence.\n")
    conflict = invoke("turn", "--record", record_id, "--response", str(response))
    assert conflict["local"] == "conflict", conflict
    response.write_bytes(first_bytes)

    fields = (
        "--record",
        record_id,
        "--bundle",
        str(folder),
        "--identity-map",
        str(mapping),
    )
    completed = invoke("complete", *fields)
    assert completed["local"] == "completed", completed
    complete_tip = repo.tip()
    assert complete_tip == repo.shared
    repeated = invoke("complete", *fields)
    assert repeated["local"] == "completed", repeated
    assert complete_tip == repo.tip() == repo.shared
    final = read_evidence().document_reviews[record_id]
    assert set(final.turns) == {(1, "reviewer"), (1, "author")}
    assert final.turns[(1, "reviewer")] == prior
    assert final.opening == initial.opening
    assert final.completion.started_at == initial.opening.opened_at
    assert final.turns[(1, "reviewer")].start_basis == "unknown"
    assert process.observed == {patch}
    assert fur.read_bytes() == FUR
