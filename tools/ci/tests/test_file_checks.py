import subprocess
from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace

import file_checks
import pytest

CI_DIR = Path(__file__).resolve().parents[1]
SOURCE_ROOT = CI_DIR.parents[1]
RATE_DIR = "packages/aitm-usage/src/aitm_usage/rates"
RECEIPT = "packages/aitm-usage/tests/fixtures/activation/receipt.json"
TOOL_MANIFEST = "tools/ci/file-lint/package.json"


class Checkout:
    def __init__(self, root, capsys):
        self.root = root
        self.capsys = capsys
        self.tracked = set()
        self.files = {}
        self.inventory_refusal = None
        self.lint_calls = {}
        self.lint_failures = {}

    def write(self, name, data, *, tracked=True):
        path = Path(name)
        self.files[path] = data.encode("utf-8") if isinstance(data, str) else data
        if tracked:
            self.tracked.add(path)

    def inventory(self):
        if self.inventory_refusal:
            raise ValueError(self.inventory_refusal)
        return sorted(self.tracked)

    def require_regular(self, path):
        if path not in self.files:
            raise OSError("expected a regular tracked file")

    def read_tracked(self, path):
        self.require_regular(path)
        return self.files[path]

    def markdown(self, files):
        self.lint_calls["markdownlint"] = list(files)
        return self.lint_failures.get("markdownlint")

    def yaml(self, files):
        self.lint_calls["yamllint"] = list(files)
        return self.lint_failures.get("yamllint")

    def check(self):
        result = file_checks.main(
            [
                "--root",
                str(self.root),
                "--markdownlint",
                str(self.root / "markdownlint"),
                "--yamllint",
                str(self.root / "yamllint"),
            ]
        )
        output = self.capsys.readouterr()
        return SimpleNamespace(returncode=result, stdout=output.out, stderr=output.err)


@pytest.fixture
def checkout(tmp_path, capsys, monkeypatch):
    checkout = Checkout(tmp_path, capsys)

    def reject_native_process(*args, **kwargs):
        pytest.fail("file policy tried to start a native process")

    monkeypatch.setattr(subprocess, "Popen", reject_native_process)
    monkeypatch.setattr(file_checks, "TrackedCheckout", lambda root: checkout)
    monkeypatch.setattr(file_checks, "LinterCli", lambda root, markdown, yaml: checkout)
    return checkout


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
    assert checkout.lint_calls == {
        "markdownlint": [
            Path("docs/reference [v1].MD"),
            Path("docs/reference.markdown"),
        ],
        "yamllint": [
            Path("-settings.yaml"),
            Path(".github/workflows/ci.yml"),
            Path("docs/.markdownlint.yaml"),
        ],
    }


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
    checkout, data, reason
):
    path = "tools/ci/tests/fixtures/verify-pr/new.json"
    checkout.write(path, data)

    result = checkout.check()

    assert result.returncode == 1
    assert path in result.stderr
    assert reason in result.stderr.lower()


def test_tooling_manifest_still_requires_strict_json(checkout):
    checkout.write(TOOL_MANIFEST, "{")

    result = checkout.check()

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
def test_refuses_json_that_disagrees_with_its_schema(checkout, name, value, reason):
    checkout.write(name, value)

    result = checkout.check()

    assert result.returncode == 1
    assert name in result.stderr
    assert reason in result.stderr.lower()


def test_accepts_current_schema_documents(checkout):
    for name in ("tools/ci/policy.json", f"{RATE_DIR}/2026-11-09.json", RECEIPT):
        checkout.write(name, (SOURCE_ROOT / name).read_bytes())

    result = checkout.check()

    assert result.returncode == 0, result.stdout + result.stderr


def test_refuses_rate_card_version_that_disagrees_with_its_filename(checkout):
    old = SOURCE_ROOT / RATE_DIR / "2026-11-09.json"
    path = f"{RATE_DIR}/2026-11-10.json"
    checkout.write(path, old.read_bytes())

    result = checkout.check()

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
def test_holds_for_product_typescript_without_a_required_lane(checkout, name, contents):
    checkout.write(name, contents)

    result = checkout.check()

    assert result.returncode == 1
    assert "typescript: detected" in result.stderr.lower()
    assert "lane" in result.stderr.lower()
    assert name in result.stderr
    assert "typescript: not applicable" not in result.stdout.lower()


def test_reports_typescript_detection_even_when_config_json_is_invalid(checkout):
    path = "packages/web/tsconfig.json"
    checkout.write(path, "{")

    result = checkout.check()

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
    checkout.lint_failures[tool] = file_checks.LinterFailure(tool, exit_code=17)

    result = checkout.check()

    assert result.returncode == 1
    assert tool in result.stderr
    assert "17" in result.stderr


def test_missing_linter_fails_when_files_are_applicable(checkout):
    checkout.write("docs/reference.md", "# Reference")
    checkout.lint_failures["markdownlint"] = file_checks.LinterFailure(
        "markdownlint", error="No such file or directory"
    )

    result = checkout.check()

    assert result.returncode == 1
    assert "markdownlint" in result.stderr
    assert "file" in result.stderr.lower()


def test_missing_tracked_file_cannot_be_silently_skipped(checkout):
    path = Path("docs/reference.md")
    checkout.tracked.add(path)

    result = checkout.check()

    assert result.returncode == 1
    assert "docs/reference.md" in result.stderr


def test_non_git_root_fails_closed(checkout):
    checkout.inventory_refusal = "trusted Git read failed"

    result = checkout.check()

    assert result.returncode == 1
    assert "tracked" in result.stderr.lower()


def test_git_subdirectory_cannot_narrow_tracked_scope(checkout):
    checkout.write("bad.json", "{")
    checkout.write("nested/good.json", "{}")
    checkout.inventory_refusal = "--root must be the Git repository root"

    result = checkout.check()

    assert result.returncode == 1
    assert "repository root" in result.stderr.lower()
    assert checkout.lint_calls == {}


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
def test_yaml_file_wide_disable_cannot_skip_invalid_yaml(checkout, encoding):
    path = ".github/workflows/broken.yaml"
    checkout.write(path, "#  yamllint disable-file\r\nbroken: [\n".encode(encoding))

    result = checkout.check()

    assert result.returncode == 1
    assert path in result.stderr
    assert "disable-file" in result.stderr
    assert checkout.lint_calls["yamllint"] == []


def test_yaml_directive_shaped_block_content_is_left_to_yamllint(checkout):
    checkout.write(
        "example.yaml",
        "message: |\n  # yamllint disable-file\n  # yamllint disable-line\n",
    )

    result = checkout.check()

    assert result.returncode == 0, result.stdout + result.stderr
    assert checkout.lint_calls["yamllint"] == [Path("example.yaml")]


def test_markdown_cli_passes_only_literal_paths_in_an_isolated_directory(
    tmp_path, monkeypatch
):
    root = tmp_path.resolve()
    docs = Path("docs/reference [v1].MD")
    workspace = root / "isolated"
    binary = root / "tools" / "selected markdownlint"
    calls = []
    filesystem_calls = []

    def require_regular(checkout, path):
        filesystem_calls.append(("require", checkout, path))

    def read_regular(checkout, path):
        filesystem_calls.append(("read", checkout, path))
        return b"exact contents"

    def stage(checkout, paths):
        filesystem_calls.append(("stage", checkout, list(paths)))
        return nullcontext(workspace)

    def launch(argv, *, cwd, check):
        calls.append(argv)
        assert cwd == workspace
        assert check is False
        return subprocess.CompletedProcess(argv, 0)

    monkeypatch.setattr(
        file_checks,
        "_FILESYSTEM",
        SimpleNamespace(
            require_regular=require_regular,
            read_regular=read_regular,
            markdown_workspace=stage,
        ),
    )
    monkeypatch.setattr(file_checks.subprocess, "run", launch)
    checkout = file_checks.TrackedCheckout(root)
    checkout.require_regular(docs)
    assert checkout.read_tracked(docs) == b"exact contents"
    lint = file_checks.LinterCli(root, binary, root / "unused")
    assert lint.markdown([docs]) is None
    assert filesystem_calls == [
        ("require", root, docs),
        ("read", root, docs),
        ("stage", root, [docs]),
    ]
    assert calls == [
        [
            binary,
            "--no-globs",
            "--config",
            root / "tools/ci/file-lint/.markdownlint-cli2.yaml",
            ":docs/reference [v1].MD",
        ]
    ]


def test_yaml_cli_pins_config_and_does_not_treat_a_path_as_an_option(
    tmp_path, monkeypatch
):
    root = tmp_path.resolve()
    binary = root / "tools" / "selected yamllint"

    def launch(argv, *, cwd, check):
        assert argv == [
            binary,
            "--strict",
            "--config-file",
            Path("tools/ci/file-lint/yamllint.yaml"),
            "./-settings.yaml",
        ]
        assert cwd == root
        assert check is False
        return subprocess.CompletedProcess(argv, 17)

    monkeypatch.setattr(file_checks.subprocess, "run", launch)
    lint = file_checks.LinterCli(root, root / "unused", binary)
    result = lint.yaml([Path("-settings.yaml")])
    assert result == file_checks.LinterFailure("yamllint", exit_code=17)


def test_linter_cli_skips_empty_selections_and_types_launch_failure(
    tmp_path, monkeypatch
):
    root = tmp_path.resolve()
    calls = []

    def launch(argv, **kwargs):
        calls.append(argv[0])
        raise FileNotFoundError("selected tool missing")

    monkeypatch.setattr(file_checks.subprocess, "run", launch)
    binary = root / "yamllint"
    lint = file_checks.LinterCli(root, root / "unused", binary)
    assert lint.markdown([]) is None
    assert lint.yaml([]) is None
    assert lint.yaml([Path("example.yaml")]) == file_checks.LinterFailure(
        "yamllint", error="selected tool missing"
    )
    assert calls == [binary]


def test_linter_cli_reports_markdown_staging_errors(tmp_path, monkeypatch):
    def refuse_workspace(root, paths):
        raise PermissionError("temporary workspace unavailable")

    monkeypatch.setattr(
        file_checks, "_FILESYSTEM", SimpleNamespace(markdown_workspace=refuse_workspace)
    )
    root = tmp_path.resolve()
    lint = file_checks.LinterCli(root, root / "unused", root / "unused")
    result = lint.markdown([Path("example.md")])
    assert (
        str(result)
        == "could not prepare tracked Markdown: temporary workspace unavailable"
    )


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


def test_external_guard_reads_old_and_new_policy_at_exact_base(monkeypatch):
    import json
    from unittest.mock import Mock, call

    import external_call_guard as guard

    legacy = guard.python_sites(
        "tools/workflow.py", "def f(repo):\n    repo._git('status')"
    )
    accepted = {"adapters": [], "runner": []}
    historical_git = Mock(
        side_effect=[
            json.dumps({**accepted, "legacy": legacy}).encode(),
            json.dumps(accepted).encode(),
            json.dumps({**accepted, "legacy": [["truncated"]]}).encode(),
            json.dumps({**accepted, "unknown": []}).encode(),
        ]
    )
    monkeypatch.setattr(guard, "git", historical_git)

    old, new, malformed, unexplained = (digit * 40 for digit in "1234")
    guard.check_base(old)
    guard.check_base(new)
    with pytest.raises(ValueError, match="historical legacy"):
        guard.check_base(malformed)
    with pytest.raises(ValueError, match="policy keys"):
        guard.check_base(unexplained)
    with pytest.raises(ValueError, match="exact trusted base"):
        guard.check_base("trunk")
    assert historical_git.call_args_list == [
        call("show", f"{base}:{guard.POLICY}")
        for base in (old, new, malformed, unexplained)
    ]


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
                "adapters": [{"boundary": boundary, "reason": reason}],
                "runner": [],
            }
        )

    assert read_policy(
        policy(["tools/git.py", "Adapter.run", "git"], "typed adapter")
    ) == ({("tools/git.py", "Adapter.run", "git")}, [])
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

        def policy(adapters=(), runner=(), **historical):
            return json.dumps(dict(adapters=adapters, runner=runner, **historical))

        adapters, _ = read_policy(
            policy(adapters=[{"boundary": owned.boundary, "reason": "chosen adapter"}])
        )
        assert violations([owned, unowned], [], adapters) == [unowned]
        for permission in (
            policy(adapters=[{"boundary": unowned.boundary, "reason": "workflow"}]),
            policy(runner=[{"site": unowned, "reason": "workflow"}]),
        ):
            with pytest.raises(ValueError, match="Core Git host permission"):
                read_policy(permission)
        with pytest.raises(ValueError, match="Core Git host permission"):
            read_policy(policy(legacy=[unowned]), historical=True)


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


def test_external_guard_cli_refuses_unowned_and_stale_runner_sites(
    tmp_path, monkeypatch, capsys
):
    import json
    import sys

    import external_call_guard as guard

    path = "tools/workflow.py"
    source = "def work(repo):\n    repo._git('status')\n"
    monkeypatch.chdir(tmp_path)
    (tmp_path / "tools/ci").mkdir(parents=True)
    (tmp_path / path).write_text(source)
    changed = source.replace("status", "fetch")
    base = "be6d2b1d745c728f44737edd22a7be0ac17ccd35"
    (site,) = guard.python_sites(path, source)
    policy = {"adapters": [], "runner": [{"site": site, "reason": "fixture"}]}
    (tmp_path / guard.POLICY).write_text(json.dumps(policy))

    def git(*args):
        if args == ("show", f"{base}:{guard.POLICY}"):
            return json.dumps({**policy, "legacy": guard.python_sites(path, changed)})
        assert args == ("ls-files", "-z")
        return path.encode() + b"\0"

    monkeypatch.setattr(guard, "git", git)
    monkeypatch.setattr(sys, "argv", ["external_call_guard", "--base", base])
    assert guard.main() is False
    (tmp_path / path).write_text(changed)
    assert guard.main() is True
    report = capsys.readouterr().out
    assert "external git call" in report
    assert "retire stale runner git entry" in report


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


def test_external_guard_candidate_cannot_supply_legacy_or_duplicate_keys():
    import json

    import external_call_guard as guard

    legacy = guard.python_sites(
        "tools/native.py", "import sqlite3\nsqlite3.connect('facts')"
    )
    for rows in ([], legacy):
        with pytest.raises(ValueError, match="policy keys"):
            guard.read_policy(
                json.dumps({"legacy": rows, "adapters": [], "runner": []})
            )
    with pytest.raises(ValueError, match="duplicate"):
        guard.read_policy('{"adapters":[],"runner":[],"runner":[]}')
    with pytest.raises(ValueError, match="policy keys"):
        guard.read_policy('["adapters","runner"]')
    with pytest.raises(ValueError, match="arrays"):
        guard.read_policy('{"adapters":{},"runner":[]}')


def test_viewer_lane_only_covers_its_own_inputs(checkout):
    checkout.write("packages/aitm-viewer/web/src/board.ts", "export const id = 1;")
    checkout.write("packages/aitm-viewer/web/tsconfig.json", "{}")
    checkout.write(
        "packages/aitm-viewer/web/package.json",
        '{"devDependencies":{"typescript":"5"}}',
    )
    result = checkout.check()
    assert result.returncode == 0
    assert "viewer checks required" in result.stdout
    checkout.write("packages/aitm-viewer/web/other.ts", "")
    result = checkout.check()
    assert result.returncode != 0
    assert "other.ts" in result.stderr
