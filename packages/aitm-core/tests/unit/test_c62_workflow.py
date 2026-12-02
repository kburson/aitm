"""Exercise installed epic scope admission and Review gating using seeded Git facts."""

from json import loads

from typer.testing import CliRunner

from aitm_core.cli import bind, lifecycle
from aitm_core.cli.app import build_cli
from aitm_core.events import core_reducers, fold
from aitm_core.models.operations import story_event_path
from aitm_core.services import preflight_policy
from aitm_core.setup import init as bootstrap
from aitm_core.setup.init import _record_installation
from aitm_core.setup.journal import state_directory
from tests.integration.test_c28 import PROFILE
from tests.integration.test_c29 import PLAN, append, epic_fixture
from tests.integration.test_c42 import publish_fixture
from tests.support.c07 import DEFAULT, PLANNING, WORKFLOW, installation, settings_at
from tests.support.pickup import PickupRepository
from tests.support.pickup import no_processes as no_processes
from tests.unit.test_c15 import EVENTS
from tests.unit.test_c72 import ENTRIES


def abandon(raw):
    initial = loads(raw)["data"]["initial_state"]
    return append(
        raw,
        "core.state.changed",
        {
            "from": initial,
            "to": initial | {"state_id": "closed", "label": "Close", "terminal": True},
            "edge": {
                "id": "core.story.abandon",
                "workflow_id": initial["workflow_id"],
                "revision": initial["revision"],
                "source": initial["state_id"],
                "target": "closed",
                "kind": "terminal",
            },
            "mode": "enforce",
            "reason": "Obsolete variant",
            "disposition": "abandoned",
        },
    )


def test_review_requires_the_accepted_resolution_on_the_installed_route(
    tmp_path, monkeypatch, no_processes
):
    repo = PickupRepository(tmp_path)
    genesis = repo.genesis.revision
    for path, raw in (
        (".aitm.toml", settings_at(genesis).encode()),
        (WORKFLOW, PROFILE),
    ):
        commit = repo.create_commit(repo.tip_at(DEFAULT), {path: raw}, f"Land {path}")
        repo.refs[DEFAULT] = commit.revision
    anchor = installation(repo, genesis)

    def open_repository(path, ref):
        assert path.resolve() == repo.root
        assert ref in {
            PLANNING,
            "refs/heads/aitm-binding-probe",
            "refs/heads/aitm-lifecycle-probe",
        }
        return repo.at_ref(ref)

    for module in (bind, lifecycle, bootstrap):
        monkeypatch.setattr(module, "Repository", open_repository)

    def cli(*args):
        with monkeypatch.context() as patch:
            patch.chdir(repo.root)
            result = CliRunner().invoke(build_cli(), ["--json", *args])
        if not result.stdout:
            raise AssertionError(result.output) from result.exception
        return loads(result.stdout)

    def story_state(snapshot, path):
        raw = repo.read_blobs(snapshot.tree, (path,))[path]
        return fold(raw.splitlines(keepends=True), core_reducers())

    policy = preflight_policy(anchor).policy
    assert policy is not None
    files, child_path, child_raw = epic_fixture(
        policy.source.digest,
        entries=ENTRIES,
        prepare_child=lambda key, raw: abandon(raw) if key == "second" else raw,
        aggregation={
            "scope_resolutions": {
                "first": {
                    "story": 17,
                    "disposition": "abandoned",
                    "reason": "The accepted plan retires the obsolete required variant.",
                    "resolved_dependents": ["second"],
                },
                "second": {
                    "story": 18,
                    "disposition": "abandoned",
                    "reason": "The same accepted plan retires the dependent variant.",
                },
            }
        },
    )
    publish_fixture(repo, repo.tip(), files, "fixture-accepted-aggregate")
    state_directory(repo).mkdir(parents=True, exist_ok=True)
    _record_installation(anchor, policy.revision)
    bound = cli("bind", "16", "--session", "epic-owner", "--path", PLAN)
    assert bound["local"] == "completed", bound
    lease = loads(bound["evidence"][0])
    options = (
        "16",
        "--binding",
        lease["identity"],
        "--generation",
        str(lease["generation"]),
        "--session",
        "epic-owner",
    )
    pickup = cli("promote", *options)
    assert (pickup["local"], pickup["publication"]) == ("completed", "not-applicable")
    before_refusal = repo.tip()
    prior_state = (
        story_state(before_refusal, EVENTS).domains["lifecycle"].workflow_state
    )
    second_path = story_event_path(18)
    second = repo.read_blobs(before_refusal.tree, (second_path,))[second_path]
    assert (
        story_state(before_refusal, second_path)
        .domains["lifecycle"]
        .workflow_state.terminal
    )
    refused = cli("promote", *options)
    assert refused["local"] == "refused", refused
    assert (
        story_state(repo.tip(), EVENTS).domains["lifecycle"].workflow_state
        == prior_state
    )
    publish_fixture(
        repo,
        repo.tip(),
        {child_path: abandon(child_raw)},
        "fixture-resolved-required-child",
    )
    reviewed = cli("promote", *options)
    assert (reviewed["local"], reviewed["publication"]) == (
        "completed",
        "not-applicable",
    ), reviewed
    end = repo.tip()
    assert repo.read_blobs(end.tree, (second_path,))[second_path] == second
    state = story_state(end, EVENTS)
    assert state.domains["lifecycle"].workflow_state.state_id == "review"
    assert "attempts" not in state.domains
