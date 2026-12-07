import json
import sys
from copy import deepcopy
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import scheduled_sweep_flag as flag  # noqa: E402
from verify_pr import Hold  # noqa: E402

START = "2026-11-21T04:02:12Z"
END = "2026-11-21T04:07:11Z"
SHA = "a" * 40
SHARED_WORKFLOW_BLOB = "6a6c6d5d0082a98701ce9fe5a53ae85727147de6"
BOOTSTRAP_PATH = "tools/ci/gh_release.py"
ATTRIBUTES_BLOB = "57efa47b2a356febe68c8378525a5f70bebe1ab9"
TRANSPORT_PATH = "tools/ci/github_transport.py"
BINDING = {
    "issue_number": 999,
    "issue_id": 1000,
    "activation_floor": 4,
}


def attempt(number, conclusion, *, run_id=None, sha=SHA, status="completed"):
    return {
        "id": run_id or 1100000 + number,
        "run_number": number,
        "run_attempt": 1,
        "workflow_id": flag.WORKFLOW_ID,
        "path": flag.WORKFLOW,
        "event": "schedule",
        "head_branch": "trunk",
        "head_sha": sha,
        "repository": {"id": flag.REPO_ID},
        "head_repository": {"id": flag.REPO_ID},
        "check_suite_id": 50,
        "status": status,
        "conclusion": conclusion,
        "created_at": START,
        "run_started_at": START,
        "updated_at": END,
    }


def decision(run, state):
    return {
        "schema": flag.SCHEMA,
        "state": state,
        "run": {
            "repository_id": flag.REPO_ID,
            "workflow_id": flag.WORKFLOW_ID,
            "run_id": run["id"],
            "run_number": run["run_number"],
            "run_attempt": 1,
            "head_sha": run["head_sha"],
            "conclusion": run["conclusion"],
            "result_at": END,
        },
    }


def tree_entry(path, *, mode="100644", sha=SHA):
    return {
        "path": path,
        "type": "tree" if mode == "040000" else "blob",
        "mode": mode,
        "sha": sha,
    }


def shared_bootstrap_tree():
    entries = [
        tree_entry(path, mode="040000")
        for path in (
            ".github",
            ".github/workflows",
            "docs",
            "packages",
            "tools",
            "tools/ci",
        )
    ]
    entries.extend(
        tree_entry(path)
        for path in (
            ".gitignore",
            "LICENSE",
            "Makefile",
            "README.md",
            "pyproject.toml",
            "uv.lock",
            "tools/ci/unrelated.py",
        )
    )
    entries.extend(
        [
            tree_entry(".gitattributes", sha=ATTRIBUTES_BLOB),
            tree_entry(flag.WORKFLOW, sha=SHARED_WORKFLOW_BLOB),
            tree_entry(BOOTSTRAP_PATH, sha="77e8b816415f17ccce9c11b178d5bd20693a5671"),
            tree_entry(TRANSPORT_PATH, sha="0ae82888751c6f4a1f76c76f9bd623067e053a3c"),
        ]
    )
    return {"truncated": False, "sha": SHA, "tree": entries}


class Provider:
    def __init__(self, *runs):
        self.runs = {run["id"]: run for run in runs}
        self.listed = deepcopy(list(runs))
        self.original_attempts = []
        self.workflow_blob = flag.WORKFLOW_BLOB
        self.tree = shared_bootstrap_tree()
        self.tree_sources = []
        self.job_passing = True
        self.app = {"slug": "github-actions", "id": 12}
        self.attempt_error = set()
        self.history_reads = 0
        self.job = {
            "id": 60,
            "name": "reconcile",
            "run_attempt": 1,
            "status": "completed",
            "conclusion": "success",
            "started_at": START,
            "completed_at": END,
        }

    def repository(self):
        return {
            "id": flag.REPO_ID,
            "full_name": flag.REPO,
            "default_branch": "trunk",
        }

    def workflow(self):
        return {"id": flag.WORKFLOW_ID, "path": flag.WORKFLOW, "state": "active"}

    def history_count(self, start, end):
        return len(self.listed)

    def history_runs(self, start, end):
        self.history_reads += 1
        return deepcopy(self.listed)

    def original_attempt(self, run_id):
        self.original_attempts.append(run_id)
        if run_id in self.attempt_error:
            raise Hold("attempt unavailable")
        return deepcopy(self.runs[run_id])

    def optional_attempt(self, run_id):
        if run_id in self.attempt_error:
            raise Hold("cached attempt unavailable")
        return deepcopy(self.runs.get(run_id))

    def workflow_content(self, source):
        return {"sha": self.workflow_blob, "type": "file"}

    def source_tree(self, source):
        self.tree_sources.append(source)
        if self.tree is None:
            raise Hold("source tree unavailable")
        return self.tree

    def check_suite(self, suite_id):
        assert suite_id == 50
        return {"id": 50, "head_sha": SHA, "head_branch": "trunk", "app": self.app}

    def check_run(self, job_id):
        assert job_id == 60
        return dict(self.job, head_sha=SHA, app=self.app, check_suite={"id": 50})

    def attempt_jobs(self, run_id):
        if not self.job_passing:
            return []
        return [dict(self.job, run_id=run_id, head_sha=SHA)]


class Store:
    def __init__(self, record=None, editor_id=41898282):
        self.record = record
        self.editor_id = editor_id if record else None
        self.writes = []
        self.fail_before = False
        self.fail_after = False

    def read(self):
        return flag.Snapshot(
            flag.render_body(self.record), None, self.editor_id, self.record
        )

    def write(self, body):
        self.writes.append(body)
        if self.fail_before:
            self.fail_before = False
            raise Hold("ambiguous")
        self.record = flag.parse_body(body)
        self.editor_id = 41898282
        if self.fail_after:
            raise Hold("ambiguous")


def test_failure_refresh_clear_and_replayed_notification():
    first, newer, passed = (
        attempt(5, "failure"),
        attempt(7, "timed_out"),
        attempt(8, "success"),
    )
    store = Store()
    assert flag.publish(Provider(first), store) == "active"
    assert store.record == decision(first, "active")
    assert flag.publish(Provider(first, newer), store) == "active"
    assert store.record == decision(newer, "active")
    github = Provider(newer, first, passed)
    assert flag.publish(github, store) == "clear"
    assert not github.tree_sources
    assert store.record == decision(passed, "clear")
    incomplete_index = Provider(first, newer, passed)
    incomplete_index.listed.pop()
    assert flag.publish(incomplete_index, store) == "unchanged"
    assert flag.publish(Provider(passed), store) == "unchanged"
    assert len(store.writes) == 3


def test_manually_rerun_failure_stays_decisive_original_attempt():
    run = attempt(5, "failure")
    github = Provider(run)
    github.listed[0].update(run_attempt=2, conclusion="success")
    store = Store()
    assert flag.publish(github, store) == "active"
    assert store.record == decision(run, "active")
    assert github.original_attempts == [run["id"]]


@pytest.mark.parametrize(
    "status,conclusion",
    [("queued", None), ("completed", "cancelled"), ("completed", "neutral")],
)
def test_newer_nondecisive_evidence_keeps_watermark(status, conclusion):
    first = attempt(5, "failure")
    store = Store(decision(first, "active"))
    assert (
        flag.publish(Provider(attempt(8, conclusion, status=status), first), store)
        == "unchanged"
    )
    assert not store.writes


@pytest.mark.parametrize(
    "field,value",
    [
        ("event", "workflow_dispatch"),
        ("workflow_id", 123),
        ("head_branch", "staging"),
        ("head_repository", {"id": 123}),
        ("run_attempt", 2),
        ("conclusion", "unknown"),
    ],
)
def test_invalid_higher_original_attempt_preserves_warning(field, value):
    first, newer = attempt(5, "failure"), attempt(8, "success")
    github = Provider(first, newer)
    github.runs[newer["id"]][field] = value
    store = Store(decision(first, "active"))
    with pytest.raises(Hold):
        flag.publish(github, store)
    assert not store.writes


@pytest.mark.parametrize(
    "defect", ["missing-job", "wrong-blob", "missing-attempt", "wrong-check"]
)
def test_unverified_success_never_clears(defect):
    first, passed = attempt(5, "failure"), attempt(8, "success")
    github = Provider(first, passed)
    if defect == "missing-job":
        github.job_passing = False
    elif defect == "wrong-blob":
        github.workflow_blob = SHA
    elif defect == "missing-attempt":
        github.attempt_error.add(passed["id"])
    else:
        github.app = {"slug": "other", "id": 12}
    store = Store(decision(first, "active"))
    with pytest.raises(Hold):
        flag.publish(github, store)
    assert not store.writes


def test_shared_bootstrap_success_clears_the_advisory():
    first, passed = attempt(5, "failure"), attempt(8, "success")
    github = Provider(first, passed)
    github.workflow_blob = SHARED_WORKFLOW_BLOB
    store = Store(decision(first, "active"))

    assert flag.publish(github, store) == "clear"
    assert store.record == decision(passed, "clear")
    assert github.tree_sources == [passed["head_sha"]]


@pytest.mark.parametrize(
    "bad_path,mode",
    [
        ("shutil.py", "100644"),
        ("tools.py", "100644"),
        ("tools/__init__.py", "100644"),
        ("tools/__Init__.py", "100644"),
        ("tools/Ci", "040000"),
        ("tools/ci/Gh_release.py", "100644"),
        ("tools/ci/Github_transport.py", "100644"),
        ("tools/ci/résumé.py", "100644"),
        ("tools/.gitattributes", "100644"),
        ("tools/ci/.GitAttributes", "100644"),
        ("tools/ci.py", "100644"),
        ("tools/ci/__init__.pyc", "100644"),
        ("tools/ci/gh_release", "040000"),
        ("tools/ci/github_transport.cpython-313-x86_64-linux-gnu.so", "100644"),
    ],
)
def test_shared_bootstrap_rejects_shadow_imports(bad_path, mode):
    first, passed = attempt(5, "failure"), attempt(8, "success")
    github = Provider(first, passed)
    github.workflow_blob = SHARED_WORKFLOW_BLOB
    github.tree["tree"].append(tree_entry(bad_path, mode=mode))
    store = Store(decision(first, "active"))

    with pytest.raises(Hold, match="reviewed bootstrap"):
        flag.publish(github, store)
    assert not store.writes


@pytest.mark.parametrize(
    "path,defect",
    [
        (flag.WORKFLOW, "wrong-blob"),
        (".gitattributes", "wrong-blob"),
        (BOOTSTRAP_PATH, "wrong-blob"),
        (TRANSPORT_PATH, "missing"),
        (BOOTSTRAP_PATH, "symlink"),
        (TRANSPORT_PATH, "duplicate"),
        ("tools/ci", "symlink"),
    ],
)
def test_shared_bootstrap_rejects_unverified_tree_inputs(path, defect):
    first, passed = attempt(5, "failure"), attempt(8, "success")
    github = Provider(first, passed)
    github.workflow_blob = SHARED_WORKFLOW_BLOB
    entries = github.tree["tree"]
    entry = next(row for row in entries if row["path"] == path)
    if defect == "missing":
        entries.remove(entry)
    elif defect == "wrong-blob":
        entry["sha"] = SHA
    elif defect == "symlink":
        entry.update(type="blob", mode="120000")
    else:
        entries.append(deepcopy(entry))
    store = Store(decision(first, "active"))

    with pytest.raises(Hold, match="source tree|reviewed bootstrap"):
        flag.publish(github, store)
    assert not store.writes


@pytest.mark.parametrize(
    "defect",
    [
        "unavailable",
        "truncated",
        "invalid-digest",
        "bad-list",
        "bad-entry",
        "bad-path",
        "bad-mode",
    ],
)
def test_shared_bootstrap_unavailable_tree_preserves_warning(defect):
    first, passed = attempt(5, "failure"), attempt(8, "success")
    github = Provider(first, passed)
    github.workflow_blob = SHARED_WORKFLOW_BLOB
    if defect == "unavailable":
        github.tree = None
    elif defect == "truncated":
        github.tree["truncated"] = True
    elif defect == "invalid-digest":
        github.tree["sha"] = "not-a-sha"
    elif defect == "bad-list":
        github.tree["tree"] = None
    elif defect == "bad-entry":
        github.tree["tree"].append(None)
    elif defect == "bad-path":
        github.tree["tree"].append(tree_entry("tools/ci/../__init__.py"))
    else:
        github.tree["tree"].append(tree_entry("tools/ci/test", mode="bad"))
    store = Store(decision(first, "active"))

    with pytest.raises(Hold, match="source tree"):
        flag.publish(github, store)
    assert not store.writes


def test_shared_bootstrap_still_requires_the_original_reconcile_witness():
    first, passed = attempt(5, "failure"), attempt(8, "success")
    github = Provider(first, passed)
    github.workflow_blob = SHARED_WORKFLOW_BLOB
    github.job_passing = False
    store = Store(decision(first, "active"))

    with pytest.raises(Hold, match="lacks one exact reconcile job"):
        flag.publish(github, store)
    assert github.tree_sources == [passed["head_sha"]]
    assert not store.writes


def test_sweep_provider_fetches_only_the_tree_at_the_original_source(monkeypatch):
    provider = flag.SweepGitHub("/usr/bin/gh", flag.REPO, "fake-token")
    requests = []

    def document(path):
        requests.append(path)
        return shared_bootstrap_tree()

    monkeypatch.setattr(provider, "_document", document)
    assert provider.source_tree(SHA) == shared_bootstrap_tree()
    with pytest.raises(Hold, match="invalid scheduled workflow source"):
        provider.source_tree("trunk")
    assert requests == [f"git/trees/{SHA}?recursive=1"]


def test_unstable_listing_stops_before_writing(monkeypatch):
    first, later = attempt(5, "failure"), attempt(8, "success")
    github = Provider(first)
    history_runs = github.history_runs

    def changing(start, end):
        github.listed = [first] if github.history_reads % 2 == 0 else [later]
        return history_runs(start, end)

    monkeypatch.setattr(github, "history_runs", changing)
    store = Store()
    with pytest.raises(Hold):
        flag.publish(github, store)
    assert not store.writes


@pytest.mark.parametrize("editor_id", [111, 41898282])
def test_edit_cannot_supply_a_result_or_block_the_authentic_decision(editor_id):
    edited = attempt(50, "success")
    actual = attempt(7, "failure")
    store = Store(decision(edited, "clear"), editor_id=editor_id)
    assert flag.publish(Provider(actual), store) == "active"
    assert store.record == decision(actual, "active")
    assert len(store.writes) == 1


def test_authentic_attempt_repairs_a_contradictory_cached_result():
    actual = attempt(5, "failure")
    store = Store(decision(dict(actual, conclusion="success"), "clear"))
    assert flag.publish(Provider(actual), store) == "active"
    assert store.record == decision(actual, "active")


def test_newer_linked_attempt_unavailability_does_not_clear_warning():
    previous, older = attempt(8, "failure"), attempt(5, "success")
    github = Provider(older, previous)
    github.listed.pop()
    github.attempt_error.add(previous["id"])
    store = Store(decision(previous, "active"))
    with pytest.raises(Hold, match="cached attempt unavailable"):
        flag.publish(github, store)
    assert not store.writes


def test_unrelated_cached_link_cannot_block_verified_sweep():
    edited, actual = attempt(50, "success"), attempt(7, "failure")
    github = Provider(actual, dict(edited, event="workflow_dispatch"))
    github.listed.pop()
    store = Store(decision(edited, "clear"))
    assert flag.publish(github, store) == "active"
    assert store.record == decision(actual, "active")


def test_ambiguous_write_readback_and_retry():
    first = attempt(5, "failure")
    landed = Store()
    landed.fail_after = True
    assert flag.publish(Provider(first), landed) == "active"
    assert len(landed.writes) == 1
    delayed = Store()
    delayed.fail_before = True
    github = Provider(first)
    assert flag.publish(github, delayed) == "active"
    assert len(delayed.writes) == 2
    assert github.history_reads == 4


def test_changed_store_before_patch_never_overwrites(monkeypatch):
    store = Store()
    current = store.read
    competing = decision(attempt(7, "failure"), "active")
    reads = iter(
        [current(), flag.Snapshot(flag.render_body(competing), END, 222, competing)]
    )
    monkeypatch.setattr(store, "read", lambda: next(reads))
    with pytest.raises(Hold):
        flag.publish(Provider(attempt(5, "failure")), store)
    assert not store.writes


def test_body_strict_json_round_trip_and_canonical_link():
    record = decision(attempt(5, "failure"), "active")
    body = flag.render_body(record)
    assert flag.parse_body(body) == record
    assert flag.attempt_url(record["run"]) in body
    assert flag.parse_body(flag.render_body(None)) is None
    for malformed in (
        body.replace('"state": "active",', '"state": "active", "state": "active",'),
        body.replace('"run_attempt": 1', '"run_attempt": true'),
        body.replace("sweep failed", "sweep passed"),
        body + "\nextra",
    ):
        with pytest.raises(Hold):
            flag.parse_body(malformed)


def test_issue_identity_bound_and_editor_retained_as_metadata():
    record = decision(attempt(5, "failure"), "active")
    issue = {
        "number": 999,
        "databaseId": 1000,
        "state": "OPEN",
        "title": flag.TITLE,
        "body": flag.render_body(record),
        "lastEditedAt": END,
        "editor": {"__typename": "Bot", "databaseId": 222},
        "author": {"__typename": "User", "databaseId": 111},
    }
    repo = {"nameWithOwner": flag.REPO, "databaseId": flag.REPO_ID, "issue": issue}
    assert flag.validate_snapshot(repo, BINDING).record == record
    with pytest.raises(Hold):
        flag.validate_snapshot(repo, dict(BINDING, issue_id=1))
    issue["editor"] = {"__typename": "User", "databaseId": 111}
    assert flag.validate_snapshot(repo, BINDING).editor_id == 111
    issue["body"] = flag.render_body(None)
    issue.update(lastEditedAt=None, editor=None)
    assert flag.validate_snapshot(repo, BINDING).record is None
    issue["state"] = "CLOSED"
    with pytest.raises(Hold):
        flag.validate_snapshot(repo, BINDING)


def test_capped_history_subdivides_and_deduplicates_boundary(monkeypatch):
    from datetime import timedelta

    start = flag.SCHEDULE_DEPLOYED
    runs = [
        dict(
            attempt(5 + offset, "failure"),
            created_at=flag.utc_string(start + timedelta(seconds=offset)),
        )
        for offset in (1, 2, 3)
    ]

    def in_range(lower, upper):
        return [
            run
            for run in runs
            if flag.utc_string(lower) <= run["created_at"] <= flag.utc_string(upper)
        ]

    class CappedProvider:
        def history_count(self, lower, upper):
            return len(in_range(lower, upper))

        def history_runs(self, lower, upper):
            return in_range(lower, upper)

    monkeypatch.setattr(flag, "HISTORY_CAP", 3)
    actual = flag.history(CappedProvider(), start + timedelta(seconds=4))
    assert list(sorted(actual)) == [6, 7, 8]


def test_same_count_paging_rejects_duplicate_run_identity():
    first = attempt(5, "failure")
    github = Provider(first)
    github.listed = [first, first]
    store = Store()
    with pytest.raises(Hold, match="duplicate or contradictory"):
        flag.publish(github, store)
    assert not store.writes


def test_missing_history_preserves_existing_but_cannot_initialize():
    stored = decision(attempt(5, "failure"), "active")
    store = Store(stored)
    with pytest.raises(Hold, match="no verified sweep result"):
        flag.publish(Provider(), store)
    assert store.record == stored and not store.writes
    with pytest.raises(Hold, match="no verified sweep result"):
        flag.publish(Provider(), Store())


def test_equal_result_after_ambiguous_patch_does_not_retry_a_different_update(
    monkeypatch,
):
    store = Store()
    different = decision(attempt(7, "failure"), "active")

    def write(body):
        store.writes.append(body)
        store.record = different
        raise Hold("ambiguous")

    monkeypatch.setattr(store, "write", write)
    with pytest.raises(Hold, match="changed during publication"):
        flag.publish(Provider(attempt(5, "failure")), store)
    assert store.record == different and len(store.writes) == 1


def test_replacement_binding_cannot_bootstrap_from_pre_recovery_result():
    older = attempt(5, "failure")
    qualifying = attempt(7, "failure")
    store = Store()
    with pytest.raises(Hold, match="no verified sweep result"):
        flag.publish(Provider(older), store, activation_floor=7)
    assert not store.writes
    assert (
        flag.publish(Provider(older, qualifying), store, activation_floor=7) == "active"
    )
    assert store.record == decision(qualifying, "active")


def test_unverified_newer_candidate_preserves_existing_clear_over_older_failure():
    saved = attempt(5, "success")
    failure = attempt(7, "failure")
    unverified = attempt(8, "success")
    store = Store(decision(saved, "clear"))
    github = Provider(saved, failure, unverified)
    github.job_passing = False
    with pytest.raises(Hold, match="lacks one exact reconcile"):
        flag.publish(github, store)
    assert store.record == decision(saved, "clear") and not store.writes


def test_baseline_cannot_be_reinterpreted_as_a_failure():
    floor = attempt(
        4, "failure", run_id=44864075824, sha="8ab84ba0590286d4655ea94e4d9de99f25ea1f2e"
    )
    store = Store()
    with pytest.raises(Hold):
        flag.publish(Provider(floor), store)
    assert not store.writes


@pytest.mark.parametrize(
    "state,conclusion", [("active", "failure"), ("clear", "success")]
)
def test_check_authenticates_linked_attempt_without_writing(state, conclusion):
    run = attempt(7, conclusion)
    advertised = decision(run, state)
    github = Provider(run)
    store = Store(advertised)
    expected_url = (
        f"https://github.com/kburson/aitm/actions/runs/{run['id']}/attempts/1"
    )
    assert flag.check_record(github, store) == {**advertised, "run_url": expected_url}
    assert github.original_attempts == [run["id"]]
    assert not store.writes


@pytest.mark.parametrize(
    "case,reason",
    [
        ("uninitialized", "uninitialized"),
        ("malformed", "invalid-record"),
        ("unreadable", "store-unavailable"),
        ("unreachable-attempt", "evidence-unavailable"),
        ("missing-reconcile", "evidence-unavailable"),
        ("manual-run", "evidence-mismatch"),
        ("edited-conclusion", "evidence-mismatch"),
        ("edited-timestamp", "evidence-mismatch"),
        ("prior-to-activation", "invalid-record"),
    ],
)
def test_check_reports_unavailable_without_writing(case, reason, monkeypatch):
    real = attempt(7, "success")
    record = decision(real, "clear")
    github = Provider(real)
    store = Store(record)
    activation_floor = 4
    if case == "uninitialized":
        store.record = None
    elif case == "malformed":

        def malformed():
            return flag.validate_snapshot(
                {
                    "nameWithOwner": flag.REPO,
                    "databaseId": flag.REPO_ID,
                    "issue": {
                        "number": 999,
                        "databaseId": 1000,
                        "state": "OPEN",
                        "title": flag.TITLE,
                        "body": "manually edited",
                        "lastEditedAt": END,
                        "editor": None,
                    },
                },
                BINDING,
            )

        monkeypatch.setattr(store, "read", malformed)
    elif case == "unreadable":

        def unreadable():
            raise Hold("issue binding or provider read unavailable")

        monkeypatch.setattr(store, "read", unreadable)
    elif case == "unreachable-attempt":
        github.attempt_error.add(real["id"])
    elif case == "missing-reconcile":
        github.job_passing = False
    elif case == "manual-run":
        github.runs[real["id"]]["event"] = "workflow_dispatch"
    elif case == "edited-conclusion":
        github.runs[real["id"]]["conclusion"] = "failure"
    elif case == "edited-timestamp":
        record["run"]["result_at"] = START
    else:
        activation_floor = 8
    assert flag.check_record(github, store, activation_floor=activation_floor) == {
        "schema": flag.SCHEMA,
        "state": "unavailable",
        "run": None,
        "reason": reason,
    }
    assert not store.writes


@pytest.mark.parametrize("machine", [False, True])
@pytest.mark.parametrize(
    "state,conclusion",
    [("active", "failure"), ("clear", "success"), ("unavailable", None)],
)
def test_check_cli_returns_status_and_keeps_formats_consistent(
    machine, state, conclusion, monkeypatch, capsys
):
    run = attempt(7, conclusion)
    store = Store(decision(run, state) if conclusion else None)
    monkeypatch.setattr(flag.SweepGitHub, "from_cli", lambda repo: Provider(run))
    monkeypatch.setattr(flag, "IssueStore", lambda github, binding: store)
    monkeypatch.setattr(flag, "load_binding", lambda: BINDING)
    monkeypatch.delenv("GH_TOKEN", raising=False)
    expected_url = (
        f"https://github.com/kburson/aitm/actions/runs/{run['id']}/attempts/1"
    )
    assert flag.main(["check", "--json"] if machine else ["check"]) == (
        0 if conclusion else 2
    )
    result = capsys.readouterr()
    assert not result.err and not store.writes
    if machine:
        data = json.loads(result.out)
        assert data["state"] == state
        if conclusion:
            assert data == {**decision(run, state), "run_url": expected_url}
        else:
            assert data == {
                "schema": flag.SCHEMA,
                "state": "unavailable",
                "run": None,
                "reason": "uninitialized",
            }
    elif conclusion:
        assert expected_url in result.out and END in result.out
        assert ("failed" if state == "active" else "clear") in result.out
    else:
        assert "unavailable" in result.out and "uninitialized" in result.out


def test_publish_requires_actions_token_before_constructing_writable_store(
    monkeypatch, capsys
):
    provider = Provider()
    factory_calls = []

    def from_cli(repository):
        factory_calls.append(repository)
        return provider

    def publish(github, store, *, activation_floor):
        assert github is provider and store.github is provider
        assert store.binding == BINDING and store.writable
        assert activation_floor == BINDING["activation_floor"]
        return "unchanged"

    monkeypatch.setattr(flag.SweepGitHub, "from_cli", from_cli)
    monkeypatch.setattr(flag, "load_binding", lambda: BINDING)
    monkeypatch.setattr(flag, "publish", publish)
    monkeypatch.setenv("GITHUB_TOKEN", "local-read-credential")
    monkeypatch.delenv("GH_TOKEN", raising=False)
    assert flag.main(["publish"]) == 2
    assert not factory_calls
    assert "authenticated Actions token unavailable" in capsys.readouterr().err

    monkeypatch.setenv("GH_TOKEN", "fixture-actions-credential")
    assert flag.main(["publish"]) == 0
    assert factory_calls == [flag.REPO]
    assert "Scheduled sweep advisory: unchanged" in capsys.readouterr().out


def test_binding_uses_selected_regular_filesystem(tmp_path, monkeypatch):
    binding_path = tmp_path / "scheduled-sweep.json"
    monkeypatch.setattr(flag, "BINDING_PATH", binding_path)

    class BindingFilesystem:
        bytes = json.dumps(BINDING).encode("utf-8")

        def read_regular(self, root, path):
            assert root == tmp_path
            assert path == Path("scheduled-sweep.json")
            return self.bytes

    filesystem = BindingFilesystem()
    assert flag.load_binding(filesystem=filesystem) == BINDING
    filesystem.bytes = json.dumps({**BINDING, "activation_floor": 1}).encode("utf-8")
    with pytest.raises(Hold, match="invalid advisory issue binding"):
        flag.load_binding(filesystem=filesystem)
