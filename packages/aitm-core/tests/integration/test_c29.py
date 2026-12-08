"""Installed production kind selection and terminal disposition on a real Git store."""

from hashlib import sha256
from json import dumps, loads

from aitm_core.documents import canonicalize
from aitm_core.models.decomposition import PlanEntry
from aitm_core.models.documents import DocumentSchema
from aitm_core.models.operations import story_event_path
from tests.integration.test_c08 import topology as topology
from tests.integration.test_c28 import PROFILE
from tests.unit.test_c15 import EVENTS, graduated
from tests.unit.test_c72 import FIRST

PLAN = ".aitm/stories/000/16/plan/current.md"
DESIGN = ".aitm/stories/000/16/design/current.md"


def append(raw, name, facts):
    initial = loads(raw.splitlines()[0])
    sequence = len(raw.splitlines()) + 1
    row = initial | {
        "id": f"proof-{sequence}",
        "ts": initial["ts"],
        "type": name,
        "operation_id": f"proof-{sequence}",
        "sequence": sequence,
        "prior_log_digest": sha256(raw).hexdigest(),
        "data": facts,
    }
    return raw + dumps(row).encode() + b"\n"


def epic_fixture(policy, *, aggregation=None, entries=None, prepare_child=None):
    entries = {"first": FIRST} if entries is None else entries
    plan = (
        b"---\n"
        + dumps(
            {
                "schema": "aitm.doc/v1",
                "story": 16,
                "role": "plan",
                "decomposition": entries,
                **({"aggregation": aggregation} if aggregation is not None else {}),
            }
        ).encode()
        + b"\n---\nAccepted project plan.\n"
    )
    plan_identity = canonicalize(plan, DocumentSchema())
    parent = loads(graduated())
    parent["data"].update(
        kind="epic",
        initial_state={
            "workflow_id": "project",
            "revision": sha256(PROFILE).hexdigest(),
            "state_id": "plan",
            "label": "Prepare work",
        },
    )
    parent_stream = append(
        dumps(parent).encode() + b"\n",
        "core.doc.accepted",
        {
            "role": "plan",
            "path": PLAN,
            "canonical_version": "aitm.authored-content/v1",
            "canonical_digest": plan_identity.canonical_sha256,
            "raw_digest": plan_identity.raw_sha256,
            "review_refs": ["accepted"],
            "levels": ["xpr"],
            "policy_digest": policy,
            "source_planning_sha": "a" * 40,
            "plan_generation": 1,
        },
    )
    design = b'---\n{"schema":"aitm.doc/v1","story":16,"role":"design"}\n---\nAccepted design.\n'
    design_identity = canonicalize(design, DocumentSchema())
    parent_stream = append(
        parent_stream,
        "core.doc.accepted",
        {
            "role": "design",
            "path": DESIGN,
            "canonical_version": "aitm.authored-content/v1",
            "canonical_digest": design_identity.canonical_sha256,
            "raw_digest": design_identity.raw_sha256,
            "review_refs": ["accepted"],
            "levels": ["xpr"],
            "policy_digest": policy,
            "source_planning_sha": "a" * 40,
            "plan_generation": 1,
        },
    )
    empty = {"parent": None, "children": [], "blocked_by": [], "blocking": []}
    parent_stream = append(
        parent_stream,
        "core.link.changed",
        {
            "before": empty,
            "after": empty | {"children": list(range(17, 17 + len(entries)))},
        },
    )
    seeded = {}
    files = {EVENTS: parent_stream, PLAN: plan, DESIGN: design}
    for number, (key, entry) in enumerate(entries.items(), 17):
        child = loads(graduated())
        child["story"] = number
        child["data"].update(
            kind=entry["kind"],
            source_kind="plan-entry",
            source_id=f"16:{key}",
            source_digest=PlanEntry.model_validate_json(dumps(entry)).digest,
            issue=f"local-{number}",
            parent=16,
            initial_state=parent["data"]["initial_state"]
            | {"state_id": "design", "label": "Design"},
        )
        raw = dumps(child).encode() + b"\n"
        path = story_event_path(number)
        if prepare_child is not None:
            raw = prepare_child(key, raw)
        files[path] = raw
        seeded[key] = path, raw
    child_path, child_raw = seeded["first"]
    return files, child_path, child_raw
