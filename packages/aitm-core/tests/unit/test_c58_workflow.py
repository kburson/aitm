"""Replay C24 patches and check native input/output provenance from fake bundle and patch ports."""

import json
from dataclasses import replace
from hashlib import sha1
from pathlib import Path
from types import SimpleNamespace

import pytest

from aitm_core.reviews import patches
from aitm_core.reviews.native import validate_bundle
from aitm_core.reviews.policy import ReviewPolicy
from aitm_core.reviews.portable import ReviewError
from aitm_core.reviews.topology import IdentityBinding, IdentityMapping, Participant
from tests.support.bundle_filesystem import MemoryBundleFilesystem
from tests.support.pickup import no_processes as no_processes
from tests.unit.test_c24 import (
    ARTIFACT,
    BASE,
    CREATE,
    EDIT,
    FINAL,
    bundle_bytes,
    digest,
)

REVIEW = "review-c58"
START = "a" * 40
REVISION = "b" * 40
FINALIZATION = "c" * 40
ACTORS = {
    "author": ("codex", "openai", "author-model", "sha256:" + "a" * 64),
    "reviewer": ("claude-code", "anthropic", "review-model", "sha256:" + "b" * 64),
}


def _blob(raw):
    return sha1(f"blob {len(raw)}\0".encode() + raw, usedforsecurity=False).hexdigest()


def _artifact(raw):
    return {"path": ARTIFACT, "blob": _blob(raw), "digest": digest(raw)}


def _inject(filesystem, path, extra, body=""):
    before = filesystem.files[path]
    head, footer = before.data.decode().split("\n---\n", 1)
    content = (
        head.replace("level: sar", "level: xpr")
        + "\n"
        + extra
        + "---\n"
        + (body or footer)
    )
    filesystem.files[path] = replace(before, data=content.encode())


def test_native_mapping(monkeypatch, no_processes):
    filesystem = MemoryBundleFilesystem()
    root = Path("/fixture/bundle")
    filesystem.mkdir(root)
    for name, content in bundle_bytes().items():
        filesystem.write(root, name, content, mode=0o644)
    observed = set()

    def apply(workspace, path, patch):
        assert path == ARTIFACT and workspace != root
        previous, revised = {CREATE: (None, BASE), EDIT: (BASE, FINAL)}[patch]
        existing = filesystem.files.pop(workspace / path, None)
        assert (existing.data if existing else None) == previous
        filesystem.write(workspace, path, revised, mode=0o644)
        observed.add(patch)

    monkeypatch.setattr(
        patches, "GitRuntime", lambda: SimpleNamespace(apply_patch=apply)
    )
    native = root / "native"
    filesystem.mkdir(native)
    manifest_path = native / f"{REVIEW}-review-manifest.md"
    turns = []
    claims = []
    latest = None
    for index in (1, 2):
        refs = {}
        for role in ("reviewer", "author"):
            host, provider, model, fingerprint = ACTORS[role]
            submit = f"2026-11-08T00:{index * 2 + (role == 'author'):02d}:15Z"
            if index == 1:
                claim = f"2026-11-08T00:{index * 2 + (role == 'author'):02d}:12Z"
                claims.append(
                    {
                        "claim_id": f"claim-{role}",
                        "role": role,
                        "host": host,
                        "session_fingerprint": fingerprint,
                        "claimed_at": claim,
                    }
                )
            extra = (
                f"artifact_base_commit: {START}\nsession_identity_kind: native-fingerprint\n"
                f"{role}_session: {fingerprint}\nsubmitted_at: {submit}\n"
                f"agent: {{host: {host}, provider: {provider}, model_id: {model}, effort: high}}\n"
            )
            body = (
                f"## Decision\n\n{'accepted' if index == 2 else 'revisions-requested'}\n"
                if role == "reviewer"
                else ""
            )
            if (index, role) != (2, "author"):
                raw = BASE if index == 1 else FINAL
                native_file = native / f"{REVIEW}-{role}-response-{index}.md"
                content = (
                    f"<!-- protected-frontmatter -->\n\n---\nschema: ai-peer-review.response/v1\n"
                    f"review_id: {REVIEW}\nrole: {role}\nturn: {index}\ncommit_mode: normal\n"
                    f"authority_assurance: unavailable\nartifact_path: {ARTIFACT}\n"
                    f"artifact_commit: {START if index == 1 else REVISION}\nartifact_blob: {_blob(raw)}\n"
                    f"artifact_digest: {digest(raw)}\nagent: {{host: {host}, provider: {provider}, "
                    f"model_id: {model}, session_fingerprint: {fingerprint}}}\n"
                    "started_at: 2026-11-08T00:00:00Z\n"
                    f"submitted_at: {submit}\nfinding_ids: []\nanswered_finding_ids: []\n---\n{body}"
                )
                filesystem.write(native, native_file.name, content.encode(), mode=0o644)
                latest = native_file
                native_source = f"native/{native_file.name}"
                refs[f"{role}_response"] = {
                    "path": f".aitm/archive/{native_source}",
                    "digest": digest(filesystem.files[native_file].data),
                }
                extra += f"native_source: {native_source}\nnative_source_digest: {refs[f'{role}_response']['digest']}\n"
            _inject(filesystem, root / f"{role}-response-{index}.md", extra, body)
        turns.append(
            {
                "turn": index,
                "decision": "accepted" if index == 2 else "revisions-requested",
                "finding_ids": [],
                "artifact": _artifact(FINAL) if index == 1 else None,
                "commit": REVISION if index == 1 else None,
                "author_response": None,
                **refs,
            }
        )
    manifest = {
        "schema": "ai-peer-review.manifest/v1",
        "review_id": REVIEW,
        "record_id": REVIEW,
        "status": "accepted",
        "commit_mode": "normal",
        "acceptance_basis": "reviewer-consensus",
        "authority_assurance": "unavailable",
        "artifact_path": ARTIFACT,
        "startup_commit": START,
        "final_commit": REVISION,
        "artifact_history": [
            {**_artifact(BASE), "turn": 0, "commit": START},
            {**_artifact(FINAL), "turn": 1, "commit": REVISION},
        ],
        "turns": turns,
        "claims": claims,
        "runtime": {
            "classification": "XPR",
            **{
                role: dict(zip(("host", "provider", "model_id"), data[:3], strict=True))
                | {"effort": "high"}
                for role, data in ACTORS.items()
            },
        },
    }
    filesystem.write(
        native,
        manifest_path.name,
        ("# Review manifest\n\n```json\n" + json.dumps(manifest) + "\n```\n").encode(),
        mode=0o644,
    )
    _inject(
        filesystem,
        root / "review-manifest.md",
        (
            f"artifact_base_commit: {START}\nnative_review_id: {REVIEW}\nnative_status: accepted\n"
            f"native_revision_commit: {REVISION}\nnative_finalization_commit: {FINALIZATION}\n"
            "session_identity_kind: native-fingerprint\ncommit_mode: normal\nauthority_assurance: unavailable\n"
        ),
    )
    identities = IdentityMapping(
        "fixture public fingerprints",
        tuple(
            IdentityBinding(
                Participant("native-fingerprint", fingerprint, provider), role, provider
            )
            for role, (_, provider, _, fingerprint) in ACTORS.items()
        ),
    )
    policy = ReviewPolicy(("native-consensus-authority-unavailable",), identities)
    originals_before = dict(filesystem.files)

    result = validate_bundle(root, policy, filesystem=filesystem)
    assert result.record.final_bytes == FINAL
    assert observed == {CREATE, EDIT}
    facts = result.native
    assert facts.revision_commit == REVISION
    assert facts.finalization_commit == FINALIZATION
    assert facts.turns[0].anchor.basis == "claim"
    assert facts.turns[0].anchor.started_at == claims[0]["claimed_at"]
    assert facts.turns[-1].anchor.basis == "prior-submit"
    assert facts.turns[-1].source_digest == digest(filesystem.files[latest].data)
    assert filesystem.files == originals_before

    portable_manifest = root / "review-manifest.md"
    assert facts.finalization_source.path == portable_manifest.name
    content = filesystem.files[portable_manifest]
    assert facts.finalization_source.digest == digest(content.data)
    filesystem.files[portable_manifest] = replace(
        content,
        data=content.data.replace(
            f"native_finalization_commit: {FINALIZATION}\n".encode(), b""
        ),
    )
    with pytest.raises(ReviewError, match="finalization reference"):
        validate_bundle(root, policy, filesystem=filesystem)
