import json
import os
from hashlib import sha1
from pathlib import Path
from struct import pack
from zlib import compress

import pytest
from path_map import (
    cache_key,
    full_suite_needed,
    main,
    paths_from_compare,
    select,
    select_trees,
)

MAP = json.loads(
    (Path(__file__).resolve().parents[1] / "path_map.json").read_text(encoding="utf-8")
)
WORKFLOW = (
    Path(__file__).resolve().parents[3] / ".github" / "workflows" / "ci.yml"
).read_text(encoding="utf-8")
GROK = "packages/aitm-usage/src/aitm_usage/sources/grok.py"
GROK_TEST = "packages/aitm-usage/tests/test_grok.py"
FIXTURE = "packages/aitm-usage/tests/fixtures/grok/headless.json"


def test_maintained_map_falls_back_for_unqualified_or_control_inputs():
    assert {rule["prefix"]: rule.get("tests") for rule in MAP["rules"]}[FIXTURE] == [
        GROK_TEST
    ]
    for path in (
        "tools/ci/path_map.json",
        "tools/ci/path_map.py",
        ".github/workflows/ci.yml",
        "packages/aitm-usage/tests/conftest.py",
        "packages/aitm-usage/pyproject.toml",
        "packages/aitm-usage/src/aitm_usage/cli.py",
        "packages/aitm-usage/src/aitm_usage/rates/2026-11-09.json",
        "packages/aitm-usage/tests/test_grok.py",
        "../secret.py",
        "",
    ):
        selection = select([path] if path else [], MAP)
        assert selection["mode"] == "full"
        assert selection.get("reason") or selection["paths"][0]["reason"]
    assert select([LEDGER], MAP)["mode"] == "full"


def test_selection_explanation_is_ordered_and_key_tracks_selection(audit):
    base, rules = audit
    candidate = {**base, FIXTURE: _entry("f"), "README.md": _entry("f")}
    a = select([FIXTURE, "README.md"], rules, base=base, candidate=candidate)
    b = select(["README.md", FIXTURE], rules, base=base, candidate=candidate)
    assert a == b
    assert len(a["key"]) == 64
    assert select_trees(base, {**base, HOOK: _entry("f")}, rules)["key"] != a["key"]


@pytest.mark.parametrize(
    ("event", "mode", "hit", "needed"),
    [
        ("push", "mapped", False, False),
        ("pull_request", "full", False, False),
        ("pull_request", "mapped", True, False),
        ("pull_request", "mapped", False, True),
        ("pull_request", "checks", False, True),
        ("pull_request", "checks", True, False),
        ("pull_request", "unknown", False, True),
        ("pull_request", "mapped", None, True),
    ],
)
def test_full_suite_runs_once_per_narrowed_selection(event, mode, hit, needed):
    assert full_suite_needed(event, mode, hit) is needed


def test_compare_limit_cannot_narrow_the_suite(tmp_path, capsys):
    assert paths_from_compare({"files": [{"filename": GROK}]}) == [GROK]
    assert paths_from_compare({"files": [{}]}) is None
    assert paths_from_compare({"files": [{"filename": GROK}] * 300}) is None
    renamed = {
        "filename": "docs/moved.md",
        "previous_filename": ".github/workflows/ci.yml",
        "status": "renamed",
    }
    paths = paths_from_compare({"files": [renamed]})
    assert paths == ["docs/moved.md", ".github/workflows/ci.yml"]
    assert select(paths, MAP)["mode"] == "full"
    assert select(["docs/moved.md"], MAP)["mode"] == "full"
    assert (
        paths_from_compare(
            {"files": [{"filename": "docs/moved.md", "status": "renamed"}]}
        )
        is None
    )
    assert (
        paths_from_compare(
            {"files": [{"filename": "docs/moved.md", "previous_filename": ""}]}
        )
        is None
    )
    hidden = {
        "filename": "README.md",
        "previous_filename": "packages/aitm-usage/src/aitm_usage/cli.py",
        "status": "renamed",
    }
    assert select(paths_from_compare({"files": [hidden]}), MAP)["mode"] == "full"
    compare = tmp_path / "compare.json"
    changed = tmp_path / "changed.txt"
    path = tmp_path / "map.json"
    path.write_text(json.dumps(MAP), encoding="utf-8")
    compare.write_text(json.dumps({"files": [{"filename": FIXTURE}]}), encoding="utf-8")
    assert main(["--map", str(path), "--compare", str(compare)]) == 0
    assert json.loads(capsys.readouterr().out)["mode"] == "full"
    compare.write_text(
        json.dumps({"files": [{"filename": "x.py"}] * 300}), encoding="utf-8"
    )
    assert main(["--map", str(path), "--compare", str(compare)]) == 0
    assert json.loads(capsys.readouterr().out)["mode"] == "full"
    changed.write_text("README.md\n", encoding="utf-8")
    assert main(["--map", str(path), "--changed-from", str(changed)]) == 0
    assert json.loads(capsys.readouterr().out)["mode"] == "full"
    path.write_text(
        '{"schema":"aitm.path-map/v1","rules":[{"prefix":1}]}', encoding="utf-8"
    )
    assert main(["--map", str(path), "--changed-from", str(changed)]) == 0
    assert json.loads(capsys.readouterr().out)["reason"] == "invalid trusted path map"


def test_cli_reads_map_before_mode_inputs_and_tree_validation(monkeypatch, capsys):
    from unittest.mock import Mock, call

    import path_map

    policy, changed, compare = map(Path, ("map.json", "changed.txt", "compare.json"))
    contents = {
        policy: json.dumps(MAP),
        changed: "docs/café.md\n",
        compare: json.dumps({"files": [{"filename": "docs/café.md"}]}),
    }
    operations = Mock()
    filesystem = operations.filesystem
    filesystem.read_utf8.side_effect = contents.__getitem__
    read_tree = operations.read_tree
    select_candidate = Mock(return_value={"mode": "full"})
    monkeypatch.setattr(path_map, "_filesystem", filesystem)
    monkeypatch.setattr(path_map, "read_tree", read_tree)
    monkeypatch.setattr(path_map, "select_candidate", select_candidate)

    for flag, input_path in (("--changed-from", changed), ("--compare", compare)):
        operations.reset_mock()
        assert main(["--map", str(policy), flag, str(input_path)]) == 0
        result = json.loads(capsys.readouterr().out)
        assert result["paths"][0]["path"] == "docs/café.md"
        assert operations.mock_calls == [
            call.filesystem.read_utf8(policy),
            call.filesystem.read_utf8(input_path),
        ]

    operations.reset_mock()
    base, candidate = "a" * 40, "b" * 40
    with pytest.raises(SystemExit) as missing:
        main(["--map", str(policy), "--base", base])
    assert missing.value.code == 2
    assert "--base requires --candidate and --pull-number" in capsys.readouterr().err
    assert operations.mock_calls == [call.filesystem.read_utf8(policy)]
    select_candidate.assert_not_called()

    operations.reset_mock()
    assert (
        main(
            [
                "--map",
                str(policy),
                "--base",
                base,
                "--candidate",
                candidate,
                "--pull-number",
                "7",
            ]
        )
        == 0
    )
    assert json.loads(capsys.readouterr().out) == {"mode": "full"}
    assert operations.mock_calls == [
        call.filesystem.read_utf8(policy),
        call.read_tree(base),
        call.read_tree(candidate),
    ]


def test_workflow_uses_the_base_selector_and_cancels_a_superseded_run():
    assert "cancel-in-progress: ${{ github.event_name == 'pull_request' }}" in WORKFLOW
    assert "ref: ${{ env.CI_BOOTSTRAP_REVISION }}" in WORKFLOW
    assert 'test "$CHECKED_OUT" = "$CI_BOOTSTRAP_REVISION"' in WORKFLOW
    assert 'test "$BASE_CHECKED_OUT" = "$BASE"' in WORKFLOW
    assert 'test "$CHECKED_OUT" = "$GITHUB_SHA"' in WORKFLOW
    assert WORKFLOW.count('ci_bootstrap.py"') == 2
    assert '--repository "$RUNNER_TEMP/aitm-ci-tested"' in WORKFLOW
    assert '--base "$BASE" --head "$PR_HEAD"' in WORKFLOW
    assert WORKFLOW.index("Restore the full-suite stamp") < WORKFLOW.index(
        "Run parallel behavior suite and retain exact coverage"
    )
    assert "steps.full-once.outputs.hit != 'true'" in WORKFLOW
    assert "steps.qualify.outputs.cache_key" in WORKFLOW
    assert "compare/${BASE}" not in WORKFLOW


LEDGER = "packages/aitm-usage/src/aitm_usage/ledger.py"
HOOK = "packages/aitm-usage/src/aitm_usage/sources/grok_scope_hook.py"
HOOK_TEST = "packages/aitm-usage/tests/test_grok_scope_receipts.py"


def _entry(oid, mode="100644"):
    return {"mode": mode, "type": "blob", "sha": oid * 40}


@pytest.fixture
def audit():
    entries = {
        GROK_TEST: _entry("a"),
        FIXTURE: _entry("b"),
        HOOK_TEST: _entry("c"),
        HOOK: _entry("d"),
        "README.md": _entry("e"),
    }
    rules = {
        "schema": "aitm.path-map/v2",
        "full_prefixes": [".github/", "tools/ci/"],
        "full_names": ["conftest.py"],
        "rules": [
            {"prefix": "README.md", "tests": [], "reason": "repository documentation"},
            {"prefix": LEDGER, "reason": "shared Ledger consumers"},
            {
                "prefix": FIXTURE,
                "tests": [GROK_TEST],
                "reason": "Grok fixture reader",
                "consumer_digest": "b5c9a1afeff9eb53c612bb862041f82162bfd05927f44b28ae1abdead732fbd2",
            },
            {
                "prefix": HOOK,
                "tests": [HOOK_TEST],
                "reason": "scope hook consumers",
                "consumer_digest": "d2b30c3d23336a6f158798fe1ff108772b0074a8da0a9f2932fcc62ca5e15a46",
            },
        ],
        "self_tests": [],
        "children": MAP["children"],
    }
    return entries, rules


def test_qualified_fixture_and_source_are_explained(audit):
    base, rules = audit
    for path, tests, reason in (
        (FIXTURE, [GROK_TEST], "Grok fixture reader"),
        (HOOK, [HOOK_TEST], "scope hook consumers"),
    ):
        result = select_trees(base, {**base, path: _entry("f")}, rules)
        assert result["mode"] == "mapped"
        assert result["tests"] == tests
        assert result["paths"] == [
            {"path": path, "disposition": "mapped", "reason": reason, "tests": tests}
        ]


def test_unknown_path_forces_full_and_known_docs_preserve_selection(audit):
    base, rules = audit
    base["notes.md"] = _entry("a")
    docs = {**base, "README.md": _entry("f")}
    mapped = {**docs, FIXTURE: _entry("f")}
    assert select_trees(base, docs, rules)["mode"] == "checks"
    assert select_trees(base, mapped, rules)["tests"] == [GROK_TEST]
    for candidate in (
        {**base, "notes.md": _entry("b")},
        {**mapped, "notes.md": _entry("b")},
    ):
        result = select_trees(base, candidate, rules)
        assert result["mode"] == "full"
        assert any(
            row["path"] == "notes.md" and row["disposition"] == "full"
            for row in result["paths"]
        )
    assert select([LEDGER], rules)["paths"][0]["reason"] == "shared Ledger consumers"


def test_changed_consumers_and_moves_force_full(audit):
    base, rules = audit
    changed_base = {
        **base,
        "packages/aitm-usage/tests/test_new_consumer.py": _entry("f"),
    }
    assert (
        select_trees(changed_base, {**changed_base, FIXTURE: _entry("c")}, rules)[
            "mode"
        ]
        == "full"
    )
    deleted = {path: entry for path, entry in base.items() if path != FIXTURE}
    moved = {**deleted, "docs/moved.json": base[FIXTURE]}
    assert select_trees(base, moved, rules)["mode"] == "full"
    assert [row["path"] for row in select_trees(base, moved, rules)["paths"]] == [
        "docs/moved.json",
        FIXTURE,
    ]
    assert (
        select_trees(base, {**base, FIXTURE: _entry("f", "120000")}, rules)["mode"]
        == "full"
    )
    result = select_trees(
        base, {**base, GROK_TEST: _entry("b"), FIXTURE: _entry("f")}, rules
    )
    assert result["mode"] == "full"


def test_cache_key_is_exact_and_rejects_unsafe_values():
    selected = {"key": "c" * 64}
    key = cache_key(12, selected, base="a" * 40, policy="b" * 64)
    assert key == f"pr-12-full-v2-{'a' * 40}-{'b' * 64}-{'c' * 64}"
    assert cache_key(13, selected, base="a" * 40, policy="b" * 64) != key
    assert cache_key(12, selected, base="d" * 40, policy="b" * 64) != key
    assert cache_key(12, selected, base="a" * 40, policy="d" * 64) != key
    assert cache_key(12, {"key": "d" * 64}, base="a" * 40, policy="b" * 64) != key
    with pytest.raises(ValueError):
        cache_key(12, selected, base="wrong", policy="b" * 64)


@pytest.mark.parametrize(
    "control", ["conftest.py", "packages/conftest.py", ".github/workflows/ci.yml"]
)
def test_landed_shared_controls_expire_the_consumer_audit(audit, control):
    base, rules = audit
    base[control] = _entry("f")
    current = {**base, FIXTURE: _entry("c")}
    result = select_trees(base, current, rules)
    assert result["mode"] == "full"
    assert result["paths"][0]["reason"] == "audited consumer scope changed"


def test_stamp_is_published_after_attested_success_and_bound_to_a_completed_run(
    monkeypatch, capsys
):
    import sys
    from types import SimpleNamespace

    assert WORKFLOW.index("- name: Publish the full-suite stamp") > WORKFLOW.index(
        "Copy the bundle to the evidence directory"
    )
    restore = WORKFLOW.split("- name: Restore the full-suite stamp", 1)[1].split(
        "\n      - ", 1
    )[0]
    assert "restore-stamp" in restore
    assert "from tools.ci.path_map import TrustedGit" in restore
    assert '"$RUNNER_TEMP/aitm-ci-bootstrap" "$BASE"' in restore
    assert "git rev-parse" not in restore
    program = restore.split("<<'PY'\n", 1)[1].split("\n          PY", 1)[0]
    program = "\n".join(
        line.removeprefix("          ") for line in program.splitlines()
    )
    base, oid = "a" * 40, "b" * 40
    entry = SimpleNamespace(
        path=b".github/workflows/ci.yml", kind="blob", mode="100644", object_id=oid
    )
    calls = []

    class FixtureGit:
        def __init__(self, root):
            assert root == Path.cwd()

        def entries(self, revision, path, *, maximum):
            calls.append((revision, path, maximum))
            return (entry,)

    monkeypatch.setattr(sys, "argv", ["-", "/runner/pinned-bootstrap", base])
    monkeypatch.setattr(sys, "path", sys.path.copy())
    monkeypatch.setitem(
        sys.modules, "tools.ci.path_map", SimpleNamespace(TrustedGit=FixtureGit)
    )
    exec(program, {})
    assert capsys.readouterr().out == oid + "\n"
    assert calls == [(base, ".github/workflows/ci.yml", 4096)]
    entry.mode = "120000"
    with pytest.raises(SystemExit, match="regular blob"):
        exec(program, {})
    assert (
        '"$STAMP_KEY" "$PR_NUMBER" "$BASE" "$GITHUB_BASE_REF" "$GITHUB_HEAD_REF" "$trusted_workflow"'
        in restore
    )


def _seed_trusted_git_checkout(repo: Path, name: bytes, content: bytes) -> None:
    """Seed a single-file SHA-1 checkout and a checksum-valid Git v2 index."""
    metadata = repo / ".git"
    objects = metadata / "objects"
    objects.mkdir(parents=True)
    refs = metadata / "refs" / "heads"
    refs.mkdir(parents=True)
    (metadata / "HEAD").write_bytes(b"ref: refs/heads/trunk\n")
    (metadata / "config").write_bytes(
        b"[core]\nrepositoryformatversion = 0\nbare = false\n"
    )

    def write_object(kind: bytes, body: bytes) -> bytes:
        raw = kind + b" " + str(len(body)).encode("ascii") + b"\0" + body
        oid = sha1(raw)
        location = objects / oid.hexdigest()[:2] / oid.hexdigest()[2:]
        location.parent.mkdir(exist_ok=True)
        location.write_bytes(compress(raw))
        return oid.digest()

    blob = write_object(b"blob", content)
    tree = write_object(b"tree", b"100644 " + name + b"\0" + blob)
    identity = b"Fixture <fixture@example.invalid> 1700000000 +0000"
    commit = write_object(
        b"commit",
        b"tree "
        + tree.hex().encode("ascii")
        + b"\nauthor "
        + identity
        + b"\ncommitter "
        + identity
        + b"\n\nfixture\n",
    )
    (refs / "trunk").write_bytes(commit.hex().encode("ascii") + b"\n")
    (repo / os.fsdecode(name)).write_bytes(content)

    # Index stat fields are unset. Git reads this stage-zero entry by its mode,
    # size, object ID and name length. NULs terminate and align the entry.
    stat_fields = (0, 0, 0, 0, 0, 0, 0o100644, 0, 0, len(content))
    entry = pack(">10I20sH", *stat_fields, blob, len(name)) + name
    padding = b"\0" * (8 - len(entry) % 8)
    index = pack(">4sII", b"DIRC", 2, 1) + entry + padding
    (metadata / "index").write_bytes(index + sha1(index).digest())


def test_trusted_git_reads_exact_bytes_and_ignores_ambient_runtime(
    tmp_path, monkeypatch
):
    from path_map import TrustedGit

    repo = tmp_path / "checkout"
    name = os.fsencode("tracked-é.txt")
    _seed_trusted_git_checkout(repo, name, b"exact\x00bytes\n")
    candidate = tmp_path / "candidate"
    candidate.mkdir()
    shadow = candidate / "git"
    shadow.write_text("#!/bin/sh\nexit 99\n")
    shadow.chmod(0o755)
    monkeypatch.setenv("PATH", f"{candidate}{os.pathsep}{os.defpath}")
    monkeypatch.setenv("PYTHONPATH", str(candidate))
    monkeypatch.setenv("GIT_DIR", str(candidate))

    adapter = TrustedGit(repo)
    commit = adapter.head()
    tree = adapter.tree(commit)
    (entry,) = adapter.entries(commit)
    blob = sha1(b"blob 12\0exact\x00bytes\n").digest()
    tree_bytes = b"100644 " + name + b"\0" + blob
    assert tree == sha1(f"tree {len(tree_bytes)}\0".encode() + tree_bytes).hexdigest()
    assert entry.path == name and entry.mode == "100644" and entry.kind == "blob"
    assert adapter.blob(entry.object_id) == b"exact\x00bytes\n"
    assert adapter.tracked_paths() == (name,)


def test_copied_base_selector_runs_in_isolated_python(tmp_path, monkeypatch):
    import shutil
    import subprocess
    import sys

    base = tmp_path / "trusted-base"
    base.mkdir()
    raw = Path(__file__).resolve().parents[1]
    copied = base / "selector.py"
    policy = base / "path_map.json"
    shutil.copyfile(raw / "path_map.py", copied)
    shutil.copyfile(raw / "path_map.json", policy)
    candidate = tmp_path / "candidate"
    candidate.mkdir()
    (candidate / "json.py").write_text("raise RuntimeError('unexpected import')\n")
    changed = base / "changed"
    changed.write_bytes(
        "tools/ci/path_map.py\r\ndocs/café.md\rREADME.md\n".encode("utf-8")
    )
    monkeypatch.setenv("PYTHONPATH", str(candidate))

    from path_map import _PathMapFilesystem

    assert (
        _PathMapFilesystem.read_utf8(changed)
        == "tools/ci/path_map.py\ndocs/café.md\nREADME.md\n"
    )
    assert WORKFLOW.count('python3 -I "$RUNNER_TEMP/aitm-ci-bootstrap/') == 2

    def run(flags, *, source="--changed-from", input_path=changed):
        return subprocess.run(
            [sys.executable, *flags, copied, "--map", policy, source, input_path],
            cwd=candidate,
            capture_output=True,
            check=False,
        )

    for flags in (("-I",), ("-E", "-s")):
        result = run(flags)
        assert result.returncode == 0, result.stderr
        selection = json.loads(result.stdout)
        assert selection["schema"] == "aitm.path-selection/v2"
        assert {item["path"] for item in selection["paths"]} == {
            "tools/ci/path_map.py",
            "docs/café.md",
            "README.md",
        }

    policy.write_bytes(b"\xff")
    malformed = run(("-E", "-s"))
    assert malformed.returncode == 0
    assert json.loads(malformed.stdout)["reason"] == "invalid trusted path map"
    policy.unlink()
    missing_policy = run(("-E", "-s"))
    assert missing_policy.returncode == 0
    assert json.loads(missing_policy.stdout) == json.loads(malformed.stdout)

    missing_input = run(("-E", "-s"), input_path=base / "missing")
    assert missing_input.returncode == 1
    assert not missing_input.stdout and b"FileNotFoundError" in missing_input.stderr

    compare = base / "compare.json"
    compare.write_bytes(b"{")
    malformed_input = run(("-E", "-s"), source="--compare", input_path=compare)
    assert malformed_input.returncode == 1
    assert not malformed_input.stdout and b"JSONDecodeError" in malformed_input.stderr
