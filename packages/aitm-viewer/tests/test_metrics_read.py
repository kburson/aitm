"""Only the separate current-Core lane imports the v2 contract."""

import json
from hashlib import sha256
from pathlib import Path

import pytest
import rfc8785
from aitm_core.metrics.codec import encode
from aitm_core.metrics.contract import Report
from aitm_core.store.state_filesystem import STATE_FILESYSTEM

from aitm_viewer.metrics_read import attach, project


def sample(**overrides):
    manifest = rfc8785.dumps(
        dict(
            project="private",
            root=8,
            story=8,
            pricing=None,
            usage_cutoff=0,
            intervals={
                "gross": [[0, 20]],
                "engagement:PRIVATE": [[0, 10]],
                "approval:PRIVATE": [[2, 20]],
                "ci": [[10, 20]],
                "PRIVATE": [[0, 5]],
                "parked": [],
            },
            dispositions=[
                dict(
                    basis="effort",
                    decision="accept_gap",
                    owner="PRIVATE",
                    recovery="recover_journal",
                    reasons=["missing_assignment"],
                )
            ],
            references=["PRIVATE"],
        )
        | overrides
    )
    body = dict(
        version="aitm.metrics/v2",
        calculation="metrics_v2",
        plan="c" * 64,
        scope=dict(project="private", root=8, story=8, tree="d" * 64),
        manifest=sha256(manifest).hexdigest(),
        cutoff_ms=20,
        cycles=[dict(cycle="PRIVATE", pickup_ms=0, ack_ms=20)],
        measures=[
            dict(
                basis="gross", unit="ms", coverage="complete", verified=20, cutoff_ms=20
            ),
            dict(
                basis="effort",
                subject="PRIVATE",
                unit="agent_ms",
                coverage="partial",
                observed=10,
                cutoff_ms=20,
                reasons=["missing_assignment", "PRIVATE"],
            ),
        ],
    )
    raw = encode(Report.model_validate_json(json.dumps(body)))
    pin = dict(
        **body["scope"],
        version=body["version"],
        digest=json.loads(raw)["digest"],
        manifest=body["manifest"],
        cutoff_ms=20,
        commit="a" * 40,
        planning_tree="b" * 40,
    )
    return pin, raw, manifest


def snapshot():
    return dict(commit="a" * 40, tree="b" * 40, stories=[dict(id=8)])


@pytest.fixture
def sidecars(monkeypatch):
    pin, raw, manifest = sample()
    files = {
        Path("demo.pin"): json.dumps(pin).encode(),
        Path("demo.json"): raw,
        Path("demo.manifest.json"): manifest,
    }
    monkeypatch.setattr(STATE_FILESYSTEM, "read_regular_nonsymlink", files.get)
    return files


@pytest.mark.parametrize("missing", ["demo.pin", "demo.json", "demo.manifest.json"])
def test_rejects_unavailable_or_nonregular_sidecar_without_mutating_snapshot(
    sidecars, missing
):
    del sidecars[Path(missing)]
    data = snapshot()
    with pytest.raises(ValueError, match="unavailable sidecar"):
        attach(data, Path("demo.pin"))
    assert data == snapshot()


def test_pinned_snapshot_projects_only_approved_fields(sidecars):
    pin = json.loads(sidecars[Path("demo.pin")])
    data = snapshot()
    attach(data, Path("demo.pin"))
    result = data["stories"][0]["timeline"]
    assert result["digest"] == pin["digest"]
    assert result["measures"][1]["observed"] == 10
    assert result["measures"][1]["reasons"] == ["missing_assignment", "other_gap"]
    assert result["intervals"]["engagement:Actor 1"] == [[0, 10]]
    assert result["intervals"]["approval:Grant 1"] == [[2, 20]]
    assert "PRIVATE" not in json.dumps(data)


@pytest.mark.parametrize(
    "change",
    [
        dict(commit="b" * 40),
        dict(planning_tree="c" * 40),
        dict(story=3),
        dict(tree="b" * 64),
        dict(root=9),
        dict(digest="a" * 64),
        dict(manifest="b" * 64),
        dict(cutoff_ms=19),
        dict(pending=True),
    ],
)
def test_mixed_or_stale_pins(change):
    pin, raw, manifest = sample()
    with pytest.raises(ValueError):
        project(snapshot(), pin | change, raw, manifest)


def test_wrong_manifest_and_unapproved_scope():
    pin, raw, manifest = sample()
    with pytest.raises(ValueError):
        project(snapshot(), pin, raw, manifest + b" ")
    with pytest.raises(ValueError):
        project(snapshot() | dict(stories=[]), pin, raw, manifest)


def test_approved_grant_ids_and_cycle_end():
    pin, raw, evidence = sample(
        intervals={"approval:G1": [[2, 20]], "approval:G2": [[7, 20]]}
    )
    result = project(snapshot(), pin | {"grants": ["G1", "G2"]}, raw, evidence)
    assert result["intervals"] == {"approval:G1": [[2, 20]], "approval:G2": [[7, 20]]}


@pytest.mark.parametrize(
    "change",
    [
        {"intervals": {"approval:G1": [[2, 19]]}},
        {"intervals": {"ci": [[2, 21]]}},
        {"intervals": {"board": [[3, 2]]}},
        {"project": "wrong"},
        {"usage_cutoff": 21},
        {"pricing": "f" * 64},
    ],
)
def test_inconsistent_sealed_manifest(change):
    with pytest.raises(ValueError):
        project(snapshot(), *sample(**change))


def test_late_price_uses_distinct_usage_cutoff():
    pin, raw, evidence = sample(pricing="f" * 64, usage_cutoff=17)
    body = json.loads(raw)["report"]
    body.update(pricing="f" * 64, predecessor="e" * 64)
    body["measures"].append(
        dict(
            basis="estimated",
            unit="money",
            coverage="complete",
            price="f" * 64,
            currency="USD",
            verified="0.2500",
            cutoff_ms=17,
        )
    )

    def revision():
        updated = encode(Report.model_validate_json(json.dumps(body)))
        return project(
            snapshot(),
            pin | dict(digest=json.loads(updated)["digest"]),
            updated,
            evidence,
        )

    result = revision()
    assert result["measures"][-1]["verified"] == "0.2500"
    assert result["measures"][0]["verified"] == 20
    assert result["pricing"] == "f" * 64 and result["predecessor"] == "e" * 64
    body["measures"][-1]["cutoff_ms"] = 16
    with pytest.raises(ValueError):
        revision()


def test_duplicate_authority_field_cannot_choose_revision(sidecars):
    path = Path("demo.pin")
    sidecars[path] = b'{"story": 1, "story": 2}'
    with pytest.raises(ValueError, match="ambiguous authority"):
        attach(snapshot(), path)
