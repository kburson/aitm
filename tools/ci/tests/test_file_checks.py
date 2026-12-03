import os
import shlex
from pathlib import Path
from types import SimpleNamespace

import pytest
from file_checks_fixture import guard_processes, run_cli

CI_DIR = Path(__file__).resolve().parents[1]
SOURCE_ROOT = CI_DIR.parents[1]
RATE_DIR = "packages/aitm-usage/src/aitm_usage/rates"
RECEIPT = "packages/aitm-usage/tests/fixtures/activation/receipt.json"
TOOL_MANIFEST = "tools/ci/file-lint/package.json"


class Checkout:
    def __init__(self, directory):
        self.root = directory / "checkout"
        self.root.mkdir()
        (self.root / ".git").mkdir()
        self.tracked = set()
        self.manifest = directory / "tracked-files.json"
        self.tools = directory / "test tools"
        self.tools.mkdir()
        self.executable("markdownlint")
        self.executable("yamllint")

    def write(self, name, data, *, tracked=True):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data.encode("utf-8") if isinstance(data, str) else data)
        if tracked:
            self.tracked.add(os.fsencode(name))
        return path

    def executable(self, tool, exit_code=0):
        path = self.tools / tool
        path.write_text(
            "#!/bin/sh\n"
            f'printf "%s\\n" "$@" > {shlex.quote(str(self.tools / (tool + ".argv")))}\n'
            f"find . -type f | LC_ALL=C sort > {shlex.quote(str(self.tools / (tool + '.files')))}\n"
            f'echo "ran {tool}"\n'
            f"exit {exit_code}\n",
            encoding="utf-8",
        )
        path.chmod(0o755)
        return path

    def check(self, root=None):
        markdown = self.tools / "markdownlint"
        yaml = self.tools / "yamllint"
        return run_cli(
            CI_DIR / "file_checks.py",
            self.manifest,
            self.root,
            self.tracked,
            (markdown, yaml),
            "--root",
            root or self.root,
            "--markdownlint",
            markdown,
            "--yamllint",
            yaml,
        )


@pytest.fixture
def checkout(tmp_path, request):
    request.addfinalizer(guard_processes())
    return Checkout(tmp_path)


@pytest.fixture
def policy_checkout(tmp_path, monkeypatch, capsys):
    """Run manifest and lane decisions with exact in-memory adapter responses."""
    import file_checks

    documents = {}

    def write(name, data):
        documents[Path(name)] = data.encode("utf-8") if isinstance(data, str) else data

    def read(root, path):
        assert root == tmp_path
        return documents[path]

    def no_linters(root, tool, command, files):
        assert root == tmp_path
        assert not files
        return []

    monkeypatch.setattr(file_checks, "tracked_files", lambda root: sorted(documents))
    monkeypatch.setattr(file_checks, "_FILESYSTEM", SimpleNamespace(read_regular=read))
    monkeypatch.setattr(file_checks, "lint", no_linters)

    def check():
        result = file_checks.main(
            [
                "--root",
                str(tmp_path),
                "--markdownlint",
                "markdownlint",
                "--yamllint",
                "yamllint",
            ]
        )
        output = capsys.readouterr()
        return SimpleNamespace(returncode=result, stdout=output.out, stderr=output.err)

    return SimpleNamespace(write=write, check=check)


def test_checks_only_tracked_files_and_reports_typescript_not_applicable(checkout):
    checkout.write("product.json", '{"value": 1}')
    checkout.write(
        "tools/ci/tests/fixtures/verify-pr/records.jsonl",
        '{"record": 1}\n{"record": 2}\n',
    )
    checkout.write("untracked.json", "{", tracked=False)
    checkout.write("untracked.ts", "", tracked=False)
    checkout.write("untracked.md", "bad", tracked=False)
    checkout.write(".gitignore", "generated/\n")
    checkout.write("generated/ignored.yaml", "broken: [", tracked=False)
    checkout.write("docs/reference [v1].MD", "# Reference\n")
    checkout.write("docs/reference v.md", "# Untracked glob neighbor\n", tracked=False)
    checkout.write("docs/reference.markdown", "# Another reference\n")
    checkout.write(
        ".markdownlint-cli2.yaml", "config: {default: false}\n", tracked=False
    )
    checkout.write("docs/.markdownlint.yaml", "default: false\n")
    checkout.write(".github/workflows/ci.yml", "name: CI\n")
    checkout.write("-settings.yaml", "setting: true\n")
    checkout.write(TOOL_MANIFEST, '{"devDependencies": {"typescript": "5"}}')
    checkout.write("package.json", '{"scripts": {"test": "node --test"}}')

    result = checkout.check()

    assert result.returncode == 0, result.stdout + result.stderr
    assert "typescript: not applicable" in result.stdout.lower()
    assert (checkout.tools / "markdownlint.argv").read_text().splitlines() == [
        "--no-globs",
        "--config",
        str(checkout.root / "tools/ci/file-lint/.markdownlint-cli2.yaml"),
        ":docs/reference [v1].MD",
        ":docs/reference.markdown",
    ]
    assert (checkout.tools / "markdownlint.files").read_text().splitlines() == [
        "./docs/reference [v1].MD",
        "./docs/reference.markdown",
    ]
    assert (checkout.tools / "yamllint.argv").read_text().splitlines() == [
        "--strict",
        "--config-file",
        "tools/ci/file-lint/yamllint.yaml",
        "./-settings.yaml",
        "./.github/workflows/ci.yml",
        "./docs/.markdownlint.yaml",
    ]


@pytest.mark.parametrize(
    ("data", "reason"),
    [
        (b'{"nested": {"a": 1, "a": 2}}', "duplicate"),
        (b'{"a": [NaN]}', "nonfinite"),
        (b'{"a": Infinity}', "nonfinite"),
        (b'{"a": -Infinity}', "nonfinite"),
        (b'{"a": "\xff"}', "utf-8"),
        ('{"a": 1}'.encode("utf-16"), "utf-8"),
        (b'{"a": 1,}', "invalid json"),
    ],
)
def test_refuses_new_malformed_tracked_json_even_in_fixture_directory(
    policy_checkout, data, reason
):
    path = "tools/ci/tests/fixtures/verify-pr/new.json"
    policy_checkout.write(path, data)

    result = policy_checkout.check()

    assert result.returncode == 1
    assert path in result.stderr
    assert reason in result.stderr.lower()


def test_tooling_manifest_still_requires_strict_json(policy_checkout):
    policy_checkout.write(TOOL_MANIFEST, "{")

    result = policy_checkout.check()

    assert result.returncode == 1
    assert TOOL_MANIFEST in result.stderr


@pytest.mark.parametrize(
    ("name", "value", "reason"),
    [
        ("tools/ci/policy.json", "{}", "policy"),
        ("data/copied-policy.json", '{"schema": "aitm.ci-policy/v1"}', "policy"),
        (f"{RATE_DIR}/2026-11-09.json", "{}", "rate card"),
        (RECEIPT, "{}", "activation receipt"),
        (
            "data/copied-receipt.json",
            '{"schema": "aitm-usage-activation/v1"}',
            "activation receipt",
        ),
    ],
)
def test_refuses_json_that_disagrees_with_its_schema(
    policy_checkout, name, value, reason
):
    policy_checkout.write(name, value)

    result = policy_checkout.check()

    assert result.returncode == 1
    assert name in result.stderr
    assert reason in result.stderr.lower()


def test_accepts_current_schema_documents(policy_checkout):
    for name in ("tools/ci/policy.json", f"{RATE_DIR}/2026-11-09.json", RECEIPT):
        policy_checkout.write(name, (SOURCE_ROOT / name).read_bytes())

    result = policy_checkout.check()

    assert result.returncode == 0, result.stdout + result.stderr


def test_refuses_rate_card_version_that_disagrees_with_its_filename(policy_checkout):
    old = SOURCE_ROOT / RATE_DIR / "2026-11-09.json"
    path = f"{RATE_DIR}/2026-11-10.json"
    policy_checkout.write(path, old.read_bytes())

    result = policy_checkout.check()

    assert result.returncode == 1
    assert path in result.stderr
    assert "version" in result.stderr


@pytest.mark.parametrize(
    ("name", "contents"),
    [
        ("packages/web/src/index.ts", "export const answer = 42;"),
        ("packages/web/src/index.tsx", "export const answer = 42;"),
        ("packages/web/src/index.mts", "export const answer = 42;"),
        ("packages/web/src/index.cts", "export const answer = 42;"),
        ("packages/web/tsconfig.json", "{}"),
        ("packages/web/tsconfig.build.json", "{}"),
        ("packages/web/package.json", '{"devDependencies": {"typescript": "5"}}'),
        ("packages/web/package.json", '{"typings": "dist/index.d.ts"}'),
        ("packages/web/package.json", '{"main": "./src/index.ts"}'),
        ("packages/web/package.json", '{"module": "./src/index.tsx"}'),
        ("packages/web/package.json", '{"scripts": {"typecheck": "tsc --noEmit"}}'),
        (
            "tools/ci/file-lint/unrelated/package.json",
            '{"peerDependencies": {"typescript": "*"}}',
        ),
    ],
)
def test_holds_for_product_typescript_without_a_required_lane(
    policy_checkout, name, contents
):
    policy_checkout.write(name, contents)

    result = policy_checkout.check()

    assert result.returncode == 1
    assert "typescript: detected" in result.stderr.lower()
    assert "lane" in result.stderr.lower()
    assert name in result.stderr
    assert "typescript: not applicable" not in result.stdout.lower()


def test_reports_typescript_detection_even_when_config_json_is_invalid(policy_checkout):
    path = "packages/web/tsconfig.json"
    policy_checkout.write(path, "{")

    result = policy_checkout.check()

    assert result.returncode == 1
    assert "typescript: detected" in result.stderr.lower()
    assert "invalid json" in result.stderr.lower()
    assert path in result.stderr


@pytest.mark.parametrize(
    ("tool", "path"),
    [("markdownlint", "doc.md"), ("yamllint", ".github/workflows/broken.yaml")],
)
def test_refuses_nonzero_linter_result_and_surfaces_diagnostics(checkout, tool, path):
    checkout.write(path, "data")
    checkout.executable(tool, 17)

    result = checkout.check()

    assert result.returncode == 1
    assert f"ran {tool}" in result.stdout
    assert tool in result.stderr
    assert "17" in result.stderr


def test_missing_linter_fails_when_files_are_applicable(checkout):
    checkout.write("docs/reference.md", "# Reference")
    (checkout.tools / "markdownlint").unlink()

    result = checkout.check()

    assert result.returncode == 1
    assert "markdownlint" in result.stderr
    assert "file" in result.stderr.lower()


def test_missing_tracked_file_cannot_be_silently_skipped(checkout):
    checkout.write("docs/reference.md", "# Reference").unlink()

    result = checkout.check()

    assert result.returncode == 1
    assert "docs/reference.md" in result.stderr


def test_non_git_root_fails_closed(checkout):
    (checkout.root / ".git").rename(checkout.root / ".not-git")

    result = checkout.check()

    assert result.returncode == 1
    assert "tracked" in result.stderr.lower()


def test_git_subdirectory_cannot_narrow_tracked_scope(checkout):
    checkout.write("bad.json", "{")
    subdirectory = checkout.write("nested/good.json", "{}").parent

    result = checkout.check(root=subdirectory)

    assert result.returncode == 1
    assert "repository root" in result.stderr.lower()


@pytest.mark.parametrize(
    "encoding",
    [
        "utf-8",
        "utf-8-sig",
        "utf-16",
        "utf-32",
        "utf-16-le",
        "utf-16-be",
        "utf-32-le",
        "utf-32-be",
    ],
)
def test_yaml_file_wide_disable_cannot_skip_invalid_yaml(policy_checkout, encoding):
    path = ".github/workflows/broken.yaml"
    policy_checkout.write(
        path, "#  yamllint disable-file\r\nbroken: [\n".encode(encoding)
    )

    result = policy_checkout.check()

    assert result.returncode == 1
    assert path in result.stderr
    assert "disable-file" in result.stderr


def test_yaml_directive_shaped_block_content_is_left_to_yamllint(checkout):
    checkout.write(
        "example.yaml",
        "message: |\n  # yamllint disable-file\n  # yamllint disable-line\n",
    )

    result = checkout.check()

    assert result.returncode == 0, result.stdout + result.stderr
    assert "ran yamllint" in result.stdout


def test_external_guard_resolves_python_import_aliases():
    from external_call_guard import python_sites

    source = """\
from subprocess import run as invoke
from urllib.request import urlopen as open_url
import requests as transport

def workflow():
    invoke(['/usr/bin/git', 'status'])
    open_url('https://api.github.com/repos/example/project')
    transport.get('https://api.github.com')
    print('git status')
"""
    sites = python_sites("packages/example/src/workflow.py", source)
    assert [(site.symbol, site.family) for site in sites] == [
        ("workflow", "process"),
        ("workflow", "git"),
        ("workflow", "http"),
        ("workflow", "http"),
    ]


def test_external_guard_records_nested_and_flag_led_shell_calls():
    from external_call_guard import shell_sites

    sites = shell_sites(
        ".github/workflows/example.yml",
        "publish/Read",
        'echo "$(command gh --hostname github.com api graphql)"\n'
        'curl --fail \\\n  "https://api.github.com/repos/example/project"\n'
        "# git status\n",
    )
    assert [(site.symbol, site.family) for site in sites] == [
        ("publish/Read", "gh"),
        ("publish/Read", "http"),
    ]


def test_external_guard_rejects_moved_and_repeated_calls():
    from external_call_guard import python_sites, violations

    before = python_sites(
        "tools/workflow.py", "from subprocess import run\nrun(['git','status'])"
    )
    moved = python_sites(
        "tools/copied.py", "from subprocess import run\nrun(['git','status'])"
    )
    assert violations(before, before, []) == []
    assert violations(before + before, before, [])
    assert violations(moved, before, [])


def test_external_guard_scopes_adapter_and_runner_permissions():
    from external_call_guard import python_sites, shell_sites, violations

    adapter = python_sites(
        "tools/git_adapter.py",
        "import subprocess\ndef read():\n    subprocess.run(['git','status'])",
    )
    caller = python_sites(
        "tools/git_adapter.py",
        "import subprocess\ndef workflow():\n    subprocess.run(['git','status'])",
    )
    bootstrap = shell_sites(
        ".github/workflows/ci.yml",
        "test/Pin",
        'test "$(git rev-parse HEAD)" = "$GITHUB_SHA"',
    )
    changed = shell_sites(
        ".github/workflows/ci.yml",
        "test/Pin",
        'test "$(git rev-parse HEAD^)" = "$GITHUB_SHA"',
    )
    assert (
        violations(adapter + bootstrap, bootstrap, [row.boundary for row in adapter])
        == []
    )
    assert violations(caller + changed, bootstrap, [row.boundary for row in adapter])


def test_external_guard_baseline_may_only_shrink(monkeypatch):
    import json

    import external_call_guard as guard

    first = guard.python_sites(
        "tools/workflow.py", "import subprocess\nsubprocess.run(['git','status'])"
    )
    unexpected = guard.python_sites(
        "tools/workflow.py", "import subprocess\nsubprocess.run(['git','push'])"
    )
    policy = {"legacy": first, "adapters": [], "runner": []}
    monkeypatch.setattr(guard, "git", lambda *args: json.dumps(policy))
    guard.check_base([], "1" * 40)
    guard.check_base(first, "1" * 40)
    with pytest.raises(ValueError, match="only shrink"):
        guard.check_base(first + unexpected, "1" * 40)
    with pytest.raises(ValueError, match="exact trusted base"):
        guard.check_base(first, "trunk")


def test_external_guard_scans_tracked_production_and_refuses_symlink(tmp_path):
    from external_call_guard import project_sites

    (tmp_path / "tools").mkdir()
    (tmp_path / "tools/run.py").write_text(
        "import subprocess as sp\nsp.run(['gh','api'])"
    )
    (tmp_path / "tools/run.sh").write_text("result=$(git status)")
    (tmp_path / "tools/pointer.py").symlink_to("run.py")
    assert [
        row.family
        for row in project_sites(
            tmp_path,
            [
                "tools/run.py",
                "tools/run.sh",
                "tools/tests/test_fixture.py",
                "docs/notes.md",
            ],
        )
    ] == ["process", "gh", "git"]
    with pytest.raises(ValueError, match="regular source"):
        project_sites(tmp_path, ["tools/pointer.py"])


def test_external_guard_validates_policy_boundaries():
    import json

    from external_call_guard import read_policy

    def policy(boundary, reason):
        return json.dumps(
            {
                "legacy": [],
                "adapters": [{"boundary": boundary, "reason": reason}],
                "runner": [],
            }
        )

    assert read_policy(
        policy(["tools/git.py", "Adapter.run", "git"], "typed adapter")
    ) == ([], {("tools/git.py", "Adapter.run", "git")}, [])
    with pytest.raises(ValueError, match="exact boundary"):
        read_policy(policy(["tools/git.py"], "too broad"))
    with pytest.raises(ValueError, match="reason"):
        read_policy(policy(["tools/git.py", "Adapter.run", "git"], ""))
    with pytest.raises(ValueError, match="keys"):
        read_policy("{}")


def test_external_guard_only_allows_core_host_io_in_provider_adapters():
    import json

    from external_call_guard import python_sites, read_policy, violations

    core = "packages/aitm-core/src/aitm_core/"
    calls = (
        (
            "import urllib.request\ndef run(url):\n    return urllib.request.urlopen(url)\n",
            "http",
        ),
        (
            "from http.client import HTTPSConnection as Client\n"
            "def run():\n    return Client('fixture.invalid').request('GET', '/')\n",
            "http",
        ),
        (
            "import subprocess\ndef run():\n    return subprocess.run(['gh', 'api', 'user'])\n",
            "gh",
        ),
    )
    for source, family in calls:
        (owned,) = python_sites(core + "providers/github.py", source)[-1:]
        (unowned,) = python_sites(core + "setup/init.py", source)[-1:]
        assert owned.family == unowned.family == family

        def policy(adapters=(), legacy=(), runner=()):
            return json.dumps(dict(adapters=adapters, legacy=legacy, runner=runner))

        _, adapters, _ = read_policy(
            policy(adapters=[{"boundary": owned.boundary, "reason": "chosen adapter"}])
        )
        assert violations([owned, unowned], [], adapters) == [unowned]
        for permission in (
            policy(adapters=[{"boundary": unowned.boundary, "reason": "workflow"}]),
            policy(legacy=[unowned]),
            policy(runner=[{"site": unowned, "reason": "workflow"}]),
        ):
            with pytest.raises(ValueError, match="Core Git host permission"):
                read_policy(permission)


def test_external_guard_tracks_raw_git_wrappers_and_argv_aliases():
    from external_call_guard import python_sites

    code = """\
import subprocess as process
import httpx as transport

def workflow(repo):
    client = transport.Client()
    argv = ["git", "status"]
    launch = process.run
    launch(argv)
    repo._git("fetch", "origin")
    client.get("https://api.github.com")
"""
    assert [row.family for row in python_sites("tools/workflow.py", code)] == [
        "process",
        "git",
        "git",
        "http",
    ]


def test_external_guard_cli_refuses_stale_legacy_entries(tmp_path, monkeypatch, capsys):
    import json
    import sys

    import external_call_guard as guard

    path = "tools/workflow.py"
    source = "import subprocess\nsubprocess.run(['git','status'])"
    monkeypatch.chdir(tmp_path)
    (tmp_path / "tools/ci").mkdir(parents=True)
    (tmp_path / path).write_text(source)
    (tmp_path / guard.POLICY).write_text(
        json.dumps(
            {"legacy": guard.python_sites(path, source), "adapters": [], "runner": []}
        )
    )
    monkeypatch.setattr(guard, "git", lambda *args: path.encode() + b"\0")
    monkeypatch.setattr(sys, "argv", ["external_call_guard"])
    assert guard.main() is False
    (tmp_path / path).write_text("")
    assert guard.main() is True
    assert "retire stale legacy git entry" in capsys.readouterr().out


def test_external_guard_workflow_keeps_step_identity(monkeypatch):
    import sys
    from types import SimpleNamespace

    from external_call_guard import workflow_sites

    workflow = {
        "jobs": {
            "one": {
                "steps": [
                    {"id": "read", "run": 'tip="$(git rev-parse HEAD)"'},
                    {
                        "name": "lookup",
                        "uses": "actions/github-script@pin",
                        "with": {"script": "github.rest.issues.get({})"},
                    },
                ]
            }
        }
    }
    monkeypatch.setitem(
        sys.modules, "yaml", SimpleNamespace(safe_load=lambda _: workflow)
    )
    sites = workflow_sites(".github/workflows/sample.yml", "input")
    assert [(row.symbol, row.family) for row in sites] == [
        ("one/read", "git"),
        ("one/lookup", "http"),
    ]


def test_external_guard_records_annotated_argv():
    from external_call_guard import python_sites

    code = (
        "import subprocess as proc\nargv: list[str] = ['git', 'status']\nproc.run(argv)"
    )
    assert [row.family for row in python_sites("tools/workflow.py", code)] == [
        "process",
        "git",
    ]


def test_external_guard_rejects_moved_make_recipe():
    from external_call_guard import make_sites, violations

    before = make_sites("Makefile", "one:\n\tgit status\ntwo:\n\ttrue\n")
    after = make_sites("Makefile", "one:\n\ttrue\ntwo:\n\tgit status\n")
    assert before[0].symbol == "one"
    assert violations(after, before, [])
    assert make_sites("Makefile", "one: ; git status") == before


def test_external_guard_separates_duplicate_step_names(monkeypatch):
    import sys
    from types import SimpleNamespace

    from external_call_guard import violations, workflow_sites

    steps = [{"name": "Check", "run": "git status"}, {"name": "Check", "run": "true"}]
    monkeypatch.setitem(
        sys.modules,
        "yaml",
        SimpleNamespace(safe_load=lambda _: {"jobs": {"test": {"steps": steps}}}),
    )
    before = workflow_sites(".github/workflows/example.yml", "")
    steps[0]["run"], steps[1]["run"] = steps[1]["run"], steps[0]["run"]
    assert violations(workflow_sites(".github/workflows/example.yml", ""), before, [])


def test_external_guard_ignores_unbound_or_shadowed_http_module_names():
    from external_call_guard import python_sites

    source = """\
import requests as transport
from http.client import HTTPSConnection as Client

def local(transport):
    return transport.get("row")

def local_client(Client):
    return Client("fixture.invalid").request("GET", "/")

def workflow():
    requests = {"a": 1}
    requests.values()
    transport.get("https://api.github.com")
"""
    assert len(python_sites("tools/workflow.py", source)) == 1


def test_external_guard_native_calls_keep_git_and_process_ownership_separate():
    from external_call_guard import python_sites

    source = """\
from sqlite3 import connect as database
import subprocess as commands
from os import replace as publish
from pathlib import Path as P
from builtins import open as open_file
import dataclasses as records
def collect(receiver):
    database('state.sqlite')
    commands.run(['git', 'status'])
    commands.run(['sandbox-exec', 'scan'])
    P('state').write_bytes(b'fixed')
    P('state').open('wb')
    state = P('state')
    state.open('wb')
    open_file('state', 'wb')
    records.replace(receiver)
    receiver.open('state')
    publish('temp', 'state')
    receiver.connect('local')
    'abc'.replace('a', 'b')
"""
    assert [row.family for row in python_sites("tools/operation.py", source)] == [
        "sqlite",
        "process",
        "git",
        "process",
        "filesystem",
        "filesystem",
        "filesystem",
        "filesystem",
        "filesystem",
    ]


def test_external_guard_bootstraps_only_exact_new_families(monkeypatch):
    import json

    import external_call_guard as guard

    old = guard.python_sites(
        "tools/workflow.py", "def f(repo):\n    repo._git('status')"
    )
    native = guard.python_sites(
        "tools/native.py", "import sqlite3\nsqlite3.connect('facts')"
    )
    assert len(native) == 1
    monkeypatch.setattr(guard, "NATIVE_BOOTSTRAP_DIGEST", guard.legacy_digest(native))
    monkeypatch.setattr(
        guard,
        "git",
        lambda *args: json.dumps({"legacy": old, "adapters": [], "runner": []}),
    )
    guard.check_base(old + native, guard.NATIVE_BOOTSTRAP_BASE)
    with pytest.raises(ValueError, match="baseline"):
        guard.check_base(old + native, "1" * 40)
    with pytest.raises(ValueError, match="baseline"):
        guard.check_base(old + native + native, guard.NATIVE_BOOTSTRAP_BASE)
    with pytest.raises(ValueError, match="baseline"):
        guard.check_base(old + old + native, guard.NATIVE_BOOTSTRAP_BASE)
