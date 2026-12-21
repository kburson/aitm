"""Exercise installed admission against shared logical inputs and the D2 oracle."""

import json
import sys
from hashlib import sha256
from pathlib import Path
from unittest.mock import Mock, patch

from aitm_core import dependency_export as api
from aitm_core.index.schema import IndexRow
from aitm_core.models.lifecycle import Relationships
from aitm_core.models.operations import story_event_path
from aitm_core.store.backend import Snapshot
from aitm_core.store.state_filesystem import STATE_FILESYSTEM
from aitm_viewer.local import check_contract

ROOT = Path(__file__).resolve().parents[2]
CASES = ROOT / "tools/story_dashboard/tests/fixtures/dependency-maps"


def admit(case):
    policy = case["profile"]
    scan = case["scan_input"]
    missing = set(scan["incoming_unresolved"])
    gaps = set(scan["outgoing_incomplete"])
    records = {r["id"]: r for r in case["records"]}
    grants = tuple(
        api.Permission(
            id=int(k),
            title=v,
            link=policy["links"].get(k),
            required=int(k) not in missing | gaps,
            incomplete=int(k) in gaps,
            hints_unavailable=records[int(k)]["blocking"] is None,
        )
        for k, v in policy["titles"].items()
    )
    profile = api.Profile(
        key=policy["key"],
        stories=grants,
        restricted=policy["destination"] is not None,
        include_state="state" in policy["fields"],
        include_blocking="blocking" in policy["fields"],
    )
    tip = Snapshot("fixture", "a" * 40, "b" * 40)
    repo = Mock()
    repo.tip.return_value = tip
    repo.read_commit_object.return_value = (
        b"committer Fixture <fixture@example.org> 100 +0000\n\n"
    )
    blobs = {
        story_event_path(i): json.dumps(r).encode()
        for i, r in records.items()
        if i not in missing
    }
    repo.tree_path_names_under.return_value = tuple(blobs)
    repo.read_blobs.side_effect = lambda tree, paths: {p: blobs.get(p) for p in paths}

    def fold(key, path, raw):
        r = json.loads(raw)
        links = (
            None
            if r["blocked-by"] is None
            else Relationships(
                parent=r["parent"],
                children=tuple(r["children"]),
                blocked_by=tuple(r["blocked-by"]),
                blocking=tuple(r["blocking"] or ()),
            )
        )
        return IndexRow(
            key=key,
            kind="story",
            path=path,
            story_id=r["id"],
            title=r["title"],
            text="",
            state=r["state"],
            relationships=links,
        ), ()

    pin = api.Pin(
        repository=api.repository_digest(tip.store),
        commit=tip.revision,
        tree=tip.tree,
        profile_digest=profile.digest(),
    )
    with patch.object(api, "_story", fold):
        wire = api.export_dependencies(repo, pin, profile).wire()
    if profile.restricted:
        assert "987654321" not in wire and "Secret" not in wire
    return api.DependencySnapshot.model_validate_json(wire)


def project(snapshot, epic):
    from tools.story_dashboard.dependency_graph import project_dependencies
    from tools.story_dashboard.dependency_source import (
        AdmittedSnapshot,
        Profile,
        Record,
    )

    rows = snapshot.stories
    fields = {"id", "title", "parent", "children", "blocked-by"}
    for field in ("state", "blocking"):
        if rows and all(field in row.model_fields_set for row in rows):
            fields.add(field)
    profile = Profile(
        snapshot.pin.commit,
        snapshot.profile_key,
        snapshot.pin.profile_digest,
        None,
        frozenset(fields),
    )
    source = AdmittedSnapshot(
        snapshot.pin.commit,
        snapshot.cutoff,
        profile,
        {
            r.id: Record(
                r.id,
                r.title,
                r.state,
                snapshot.lifecycle,
                r.blocked_by,
                r.blocking,
                r.link,
            )
            for r in rows
        },
        {r.id: r.parent for r in rows if r.parent is not None},
        {r.id: (r.parent, False) for r in rows},
        {child: (r.id,) for r in rows for child in r.children},
        {r.id: ("invalid-blocked-by",) for r in rows if r.blockers_incomplete},
        {r.id: r.incoming for r in rows},
        {r.id: r.outgoing for r in rows},
    )
    return project_dependencies(source, epic).as_dict()


def qualify(case):
    from tools.story_dashboard.dependency_graph import DependencyCycle

    assert case["schema"] == "aitm.dependency-map-fixture/v1"
    expected = case["expected"]
    try:
        snapshot = admit(case)
    except api.Unavailable:
        assert expected.get("error") in {
            "invalid containment",
            "invalid blockers",
            "required story unavailable",
        }
        return "held"
    try:
        result = project(snapshot, case["epic_id"])
    except DependencyCycle as exc:
        assert expected == {
            "error": "dependency cycle",
            "participants": list(exc.participants),
        }
        return "cycle"
    assert result == expected, (result, expected)
    return "matched"


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("qualification requires assertions")
    check_contract()
    sys.path.append(str(ROOT))
    schema = api.DependencySnapshot.model_json_schema()
    assert (
        sha256(json.dumps(schema, sort_keys=True).encode()).hexdigest()
        == "73770cd8b93cfeff636d7572f11ecc8031202c1a8f90863b6f84aa8ea6618b1b"
    )
    print("schema", sha256(json.dumps(schema, sort_keys=True).encode()).hexdigest())
    paths = sorted(CASES.glob("*.json"))
    assert len(paths) >= 16
    for path in paths:
        case = json.loads(STATE_FILESYSTEM.read(path))
        print(path.stem, qualify(case))
        if path.stem == "reverse-only":
            case["profile"]["fields"].remove("blocking")
            projection = project(admit(case), case["epic_id"])
            assert (
                not projection["extra_reverse"] and not projection["unreadable_reverse"]
            )
