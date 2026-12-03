"""Project pinned paths, authored documents and story evidence into index rows."""

from dataclasses import replace
from hashlib import sha256
from json import dumps, loads
from pathlib import Path

import pytest

from aitm_core.index import build
from aitm_core.index.schema import IndexRow
from aitm_core.models.lifecycle import Relationships
from aitm_core.store.backend import Snapshot
from aitm_core.store.objects import GitCommandError, Repository

STORY_PATH = ".aitm/stories/002/234/events.jsonl"
IDEA_PATH = ".aitm/ideas/2026-11/café notes.md"
DRAFT_PATH = ".aitm/drafts/2026-11/session/draft.md"
OLD_TREE = "a" * 40
NEW_TREE = "b" * 40
WORKFLOW = {
    "workflow_id": "core",
    "revision": "d" * 64,
    "state_id": "backlog",
    "label": "Backlog",
}
GRADUATION = (
    "core.story.graduated",
    {
        "kind": "story",
        "source_kind": "draft",
        "source_id": "seed-draft",
        "source_digest": "f" * 64,
        "issue": "local-234",
        "parent": 205,
        "initial_state": WORKFLOW,
    },
)


@pytest.mark.parametrize(
    ("path", "owner"),
    [
        (STORY_PATH, "story/234"),
        (".aitm/stories/002/234/attachments/notes.md", "story/234"),
        (IDEA_PATH, "idea/.aitm/ideas/2026-11/café notes.md"),
        (DRAFT_PATH, "draft/.aitm/drafts/2026-11/session/draft.md"),
        (".aitm/ideas/todo.txt", "file/.aitm/ideas/todo.txt"),
        (".aitm/ideas-old/todo.md", "file/.aitm/ideas-old/todo.md"),
        (".aitm/drafts/session/plan.md", "file/.aitm/drafts/session/plan.md"),
        (".aitm/drafts-old/draft.md", "file/.aitm/drafts-old/draft.md"),
        (".aitm/stories-old/events.jsonl", "file/.aitm/stories-old/events.jsonl"),
        ("README.md", "file/README.md"),
    ],
)
def test_owner_requires_the_exact_indexed_path_kind(path, owner):
    assert build._owner(path) == owner


class DiffRepository:
    oid_length = 40
    _oid = Repository._oid

    def __init__(self, response):
        self.response = response

    def _git(self, *args):
        assert args == (
            "diff-tree",
            "-r",
            "--no-commit-id",
            "--name-only",
            "--no-renames",
            "-z",
            OLD_TREE,
            NEW_TREE,
        )
        if isinstance(self.response, GitCommandError):
            raise self.response
        assert self.response is not None, "unexpected diff request"
        return self.response


def _index_view(diff_response):
    return build.IndexView(
        snapshot=Snapshot("index-test", "c" * 40, NEW_TREE),
        repository=DiffRepository(diff_response),
        database=Path("unused-index.sqlite"),
    )


def test_changed_owners_use_only_the_pinned_name_diff_including_removed_paths():
    diff = (
        ".aitm/stories/002/234/events.jsonl\0"
        ".aitm/stories/002/234/attachments/new note.md\0"
        ".aitm/ideas/2026-11/café notes.md\0"
        "retired.txt\0"
    ).encode()

    assert build._changed_owners(
        _index_view(diff), OLD_TREE, {"story/234", "file/unchanged.txt"}
    ) == {"story/234", "idea/.aitm/ideas/2026-11/café notes.md", "file/retired.txt"}


def test_changed_owners_accepts_an_empty_diff_as_no_changes():
    assert build._changed_owners(_index_view(b""), OLD_TREE, {"story/234"}) == set()


@pytest.mark.parametrize(
    ("previous", "diff_response"),
    [
        pytest.param("", None, id="unindexed"),
        pytest.param("abbreviated", None, id="invalid-prior-identity"),
        pytest.param(
            OLD_TREE, GitCommandError("diff-tree", b"missing tree"), id="git-failed"
        ),
    ],
)
def test_changed_owners_conservatively_rebuilds_without_a_trustworthy_diff(
    previous, diff_response
):
    assert build._changed_owners(
        _index_view(diff_response), previous, {"story/234", "file/notes.txt"}
    ) == {"story/234", "file/notes.txt"}


@pytest.mark.parametrize(
    ("key", "path", "raw", "kind", "title", "text"),
    [
        pytest.param(
            "idea/.aitm/ideas/2026-11/café notes.md",
            IDEA_PATH,
            b"---\r\ntitle: Frontmatter title\r\n---\r\n# Heading\r\nCaf\xc3\xa9\r\n",
            "idea",
            "Frontmatter title",
            "# Heading\r\nCafé\r\n",
            id="header-title-and-decoded-body",
        ),
        pytest.param(
            "draft/.aitm/drafts/2026-11/session/draft.md",
            DRAFT_PATH,
            b"---\ntitle: 42\n---\n## Section\n#  First title  \n# Second title\n",
            "draft",
            "First title",
            "## Section\n#  First title  \n# Second title\n",
            id="non-string-title-uses-first-heading",
        ),
        pytest.param(
            "idea/.aitm/ideas/2026-11/café notes.md",
            IDEA_PATH,
            b"---\ntitle: ''\n---\nNo heading\n",
            "idea",
            "café notes",
            "No heading\n",
            id="empty-title-uses-file-stem",
        ),
        pytest.param(
            "draft/.aitm/drafts/2026-11/session/draft.md",
            DRAFT_PATH,
            b"---\ntitle: Unclosed header\n# Draft heading\nBody\n",
            "draft",
            "Draft heading",
            "---\ntitle: Unclosed header\n# Draft heading\nBody\n",
            id="malformed-frontmatter-preserves-raw-body",
        ),
    ],
)
def test_authored_projects_the_body_and_title_fallbacks(
    key, path, raw, kind, title, text
):
    assert build._authored(key, path, raw) == IndexRow(
        key=key, kind=kind, title=title, text=text, path=path
    )


def _event_records(*facts):
    records = []
    prefix = sha256()
    for sequence, (event_type, data) in enumerate(facts, 1):
        event = {
            "v": 1,
            "id": f"record-{sequence}",
            "ts": "2026-12-01T10:00:00Z",
            "type": event_type,
            "story": 234,
            "actor": {"kind": "tool"},
            "operation_id": f"operation-{sequence}",
            "sequence": sequence,
            "prior_log_digest": prefix.hexdigest(),
            "data": data,
        }
        record = dumps(event).encode() + b"\n"
        prefix.update(record)
        records.append(record)
    return tuple(records)


def _outcome(*lessons):
    return (
        "core.outcome.recorded",
        {
            "phase": "refine",
            "workflow": WORKFLOW,
            "disposition": "refined",
            "actual_agent_hours": None,
            "qualification": "unknown",
            "lessons": list(lessons),
            "proof_refs": [],
        },
    )


def test_story_projects_lifecycle_description_relationships_and_all_outcome_lessons():
    graduation, description, first_outcome, second_outcome = _event_records(
        GRADUATION,
        (
            "core.description.set",
            {
                "title": "Pinned orchard",
                "as": "operator",
                "want": "a deterministic read",
                "so_that": "I can verify it",
                "scope": "Read the pear snapshot.",
                "content_hash": "e" * 64,
            },
        ),
        _outcome("Keep the premise", "Read the pinned tree"),
        _outcome("Retain the source"),
    )
    stream = graduation + description + first_outcome + second_outcome + graduation

    row, events = build._story("story/234", STORY_PATH, stream)

    assert row == IndexRow(
        key="story/234",
        kind="story",
        title="Pinned orchard",
        text="operator\na deterministic read\nI can verify it\nRead the pear snapshot.",
        path=STORY_PATH,
        story_id=234,
        state="backlog",
        relationships=Relationships(parent=205),
        lessons=("Keep the premise", "Read the pinned tree", "Retain the source"),
    )
    assert tuple((sequence, loads(record)) for sequence, record in events) == (
        (1, loads(graduation)),
        (2, loads(description)),
        (3, loads(first_outcome)),
        (4, loads(second_outcome)),
    )


def test_story_without_description_or_evidence_projects_the_identity_and_empty_text():
    (graduation,) = _event_records(GRADUATION)

    row, events = build._story("story/234", STORY_PATH, graduation)

    assert row == IndexRow(
        key="story/234",
        kind="story",
        title="Story 234",
        text="",
        path=STORY_PATH,
        story_id=234,
        state="backlog",
        relationships=Relationships(parent=205),
    )
    assert tuple((sequence, loads(record)) for sequence, record in events) == (
        (1, loads(graduation)),
    )


def test_story_without_lifecycle_retains_opaque_event_evidence():
    (opaque,) = _event_records(("ext.note.recorded", {"note": "keep me"}))

    row, events = build._story("story/234", STORY_PATH, opaque)

    assert row is None
    assert tuple((sequence, loads(record)) for sequence, record in events) == (
        (1, loads(opaque)),
    )


def test_story_ignores_mistyped_payloads_grouped_as_outcomes(monkeypatch):
    graduation, outcome, usage = _event_records(
        GRADUATION,
        _outcome("Only typed outcomes contribute lessons"),
        (
            "core.usage.recorded",
            {
                "producer": "tool",
                "receipt_id": "receipt-2",
                "unit": "tokens",
                "quantity": 3,
                "availability": "observed",
                "proof_refs": [],
            },
        ),
    )
    fold = build.fold

    def fold_with_mistyped_fact(records, reducers):
        story = fold(records, reducers)
        evidence = story.domains["evidence"]
        facts = dict(evidence.facts)
        facts["core.outcome.recorded"] = (
            *facts["core.outcome.recorded"],
            *facts["core.usage.recorded"],
        )
        return replace(
            story, domains={**story.domains, "evidence": replace(evidence, facts=facts)}
        )

    monkeypatch.setattr(build, "fold", fold_with_mistyped_fact)

    row, _ = build._story("story/234", STORY_PATH, graduation + outcome + usage)

    assert row is not None
    assert row.lessons == ("Only typed outcomes contribute lessons",)
