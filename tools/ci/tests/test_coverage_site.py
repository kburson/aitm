"""Exercise the static public coverage report through its CLI entry point."""

import json
import re
from urllib.parse import urljoin

import pytest

from tools.ci.coverage_site import main

SHA = "b" * 40
RUN = "https://github.com/kburson/aitm/actions/runs/12/attempts/1"
SOURCE_RUN = "https://github.com/kburson/aitm/actions/runs/11"
CORE = "packages/aitm-core/src/aitm_core/core.py"
USAGE = "packages/aitm-usage/src/aitm_usage/usage.py"
TOOLING = "tools/ci/report.py"
UNMEASURED = "tools/board_sync/missing.py"
COUNTS = (
    "covered_lines",
    "num_statements",
    "missing_lines",
    "excluded_lines",
    "covered_branches",
    "missing_branches",
    "num_branches",
)


def file_report(executed, missing, excluded, taken, missed):
    return {
        "executed_lines": executed,
        "missing_lines": missing,
        "excluded_lines": excluded,
        "executed_branches": taken,
        "missing_branches": missed,
        "summary": dict(
            zip(
                COUNTS,
                (
                    len(executed),
                    len(executed) + len(missing),
                    len(missing),
                    len(excluded),
                    len(taken),
                    len(missed),
                    len(taken) + len(missed),
                ),
                strict=True,
            )
        ),
    }


def report(files):
    return {
        "meta": {"format": 3, "branch_coverage": True},
        "files": files,
        "totals": {
            field: sum(record["summary"][field] for record in files.values())
            for field in COUNTS
        },
    }


@pytest.fixture
def site(tmp_path):
    root = tmp_path / "checkout"
    output = tmp_path / "site"
    sources = {
        CORE: 'if x:\n    text = "<script>x & y</script>"\nelse:\n    skip()\nother()\n',
        USAGE: "f()\n",
        TOOLING: "if ready:\n    run()\n",
        UNMEASURED: 'private_marker = "do not render missing coverage source"\n',
    }
    for name, source in sources.items():
        target = root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(source, encoding="utf-8")
    inventory = tmp_path / "inventory"
    inventory.write_bytes(b"\0".join(name.encode() for name in sources) + b"\0")
    reports = {
        "core": report({CORE: file_report([1, 2], [4], [5], [[1, 2]], [[1, 4]])}),
        "usage": report({"src/aitm_usage/usage.py": file_report([1], [], [], [], [])}),
        "tooling": report(
            {TOOLING: file_report([], [1, 2], [], [], [[1, 2], [1, -1]])}
        ),
    }
    inputs = {name: tmp_path / f"{name}.json" for name in reports}

    def invoke(*overrides):
        for name, evidence in reports.items():
            inputs[name].write_text(json.dumps(evidence), encoding="utf-8")
        return main(
            [
                "--root",
                str(root),
                "--output",
                str(output),
                "--inventory",
                str(inventory),
                "--sha",
                SHA,
                "--run-url",
                RUN,
                "--source-run-url",
                SOURCE_RUN,
                *(
                    arg
                    for name, path in inputs.items()
                    for arg in (f"--{name}", str(path))
                ),
                *overrides,
            ]
        )

    return root, output, inventory, reports, invoke


def test_reports_package_totals_and_confined_relative_source_links(site):
    _, output, _, _, invoke = site
    assert invoke() == 0
    overview = (output / "index.html").read_text(encoding="utf-8")
    assert SHA in overview and RUN in overview and SOURCE_RUN in overview
    assert "2/3 (66.7%)" in overview and "1/2 (50.0%)" in overview
    assert "1/1 (100.0%)" in overview and "No branches" in overview
    assert "0/2 (0.0%)" in overview
    assert '<a href="coverage.json">Coverage JSON</a>' in overview
    machine = json.loads((output / "coverage.json").read_text(encoding="utf-8"))
    provenance = machine["provenance"]
    assert provenance["commit"] == SHA and provenance["source_run_url"] == SOURCE_RUN
    assert provenance["report_run_url"] == RUN
    assert re.fullmatch(r"[0-9T:-]+Z", provenance["generated_at"])
    groups = machine["components"]
    assert set(groups) == {"core", "usage", "tooling"}
    assert groups["core"]["test_scope"] == "Core Linux unit tests"
    assert groups["usage"]["files"][USAGE]["executed_lines"] == [1]
    assert groups["tooling"]["unmeasured"] == [UNMEASURED]
    assert UNMEASURED not in groups["tooling"]["files"]
    assert UNMEASURED in overview and "Not measured" in overview
    links = dict(
        (text, href)
        for href, text in re.findall(r'<a href="(files/[^"]+)">([^<]+)</a>', overview)
    )
    assert set(links) == {CORE, USAGE, TOOLING}
    report_url = "https://kburson.github.io/aitm/coverage/main/index.html"
    assert urljoin(report_url, links[CORE]).startswith(
        "https://kburson.github.io/aitm/coverage/main/files/"
    )
    page = (output / links[CORE]).read_text(encoding="utf-8")
    assert 'href="../index.html' in page
    assert "&lt;script&gt;x &amp; y&lt;/script&gt;" in page
    assert "<script>x & y</script>" not in page
    assert 'id="L1"' in page and 'href="#L4"' in page
    assert "Partial branch" in page and "Covered" in page and "Missed" in page
    assert "Excluded" in page
    assert "Exit" in (output / links[TOOLING]).read_text(encoding="utf-8")
    assert all(
        "do not render missing coverage source" not in candidate.read_text()
        for candidate in output.rglob("*.html")
    )


def test_directory_totals_include_each_measured_descendant_once(site):
    root, output, inventory, reports, invoke = site
    nested = "tools/ci/checks/& detail.py"
    source = root / nested
    source.parent.mkdir()
    source.write_text("action()\n", encoding="utf-8")
    inventory.write_bytes(inventory.read_bytes() + nested.encode() + b"\0")
    reports["tooling"] = report(
        reports["tooling"]["files"] | {nested: file_report([1], [], [], [], [])}
    )
    assert invoke() == 0
    overview = (output / "index.html").read_text(encoding="utf-8")
    roots = dict(
        (label, href)
        for href, label in re.findall(
            r'<a href="(directories/[^"]+)">Browse (Core|Usage|Tooling) directories</a>',
            overview,
        )
    )
    assert set(roots) == {"Core", "Usage", "Tooling"}
    root_url = "https://example.test/aitm/index.html"

    def page_at(url):
        return (output / url.split("/aitm/", 1)[1].split("#", 1)[0]).read_text(
            encoding="utf-8"
        )

    def follow(url, text):
        match = re.search(
            r'<a href="([^"]+)">' + re.escape(text) + "</a>", page_at(url)
        )
        assert match, text
        return urljoin(url, match[1])

    tooling = urljoin(root_url, roots["Tooling"])
    assert "2 measured · 1 unmeasured" in page_at(tooling)
    assert "1/3 (33.3%)" in page_at(tooling)
    board = follow(tooling, "board_sync/")
    assert "Not measured" in page_at(board) and "0 measured · 1 unmeasured" in page_at(
        board
    )
    ci = follow(tooling, "ci/")
    assert "1/3 (33.3%)" in page_at(ci) and "0/2 (0.0%)" in page_at(ci)
    checks = follow(ci, "checks/")
    assert "1/1 (100.0%)" in page_at(checks) and "No branches" in page_at(checks)
    annotated = follow(checks, "&amp; detail.py")
    assert "Annotated source" in page_at(annotated)
    assert follow(annotated, "checks") == checks


def test_distinct_sort_metadata_and_visible_coverage_bands(site):
    _, output, _, _, invoke = site
    assert invoke() == 0
    overview = (output / "index.html").read_text(encoding="utf-8")
    for name in ("Lines", "Branches"):
        assert re.search(r"<button[^>]+>" + name + "</button>", overview)
    for ratio, band, label in (
        ("0.0", "low", "0/2 (0.0%)"),
        ("50.0", "mid", "1/2 (50.0%)"),
        ("100.0", "high", "1/1 (100.0%)"),
    ):
        assert any(
            f'class="coverage-bar {band}"' in cell and label in cell
            for cell in re.findall(rf'<td data-coverage="{ratio}">(.*?)</td>', overview)
        )
    assert re.search(r'<td data-coverage="">[^<]*No branches</td>', overview)
    assert re.search(r'<td data-coverage="">[^<]*Not measured</td>', overview)


@pytest.mark.parametrize(
    "problem", ["outside", "dotdot", "untracked", "branch", "totals", "line", "url"]
)
def test_refuses_incomplete_or_unconfined_inputs_before_writing(site, problem):
    root, output, _, reports, invoke = site
    core = reports["core"]
    arguments = ()
    if problem in {"outside", "dotdot", "untracked"}:
        name = {
            "outside": "other/private.py",
            "dotdot": "packages/aitm-core/src/aitm_core/../private.py",
            "untracked": "packages/aitm-core/src/aitm_core/untracked.py",
        }[problem]
        core["files"][name] = core["files"].pop(CORE)
        if problem == "untracked":
            (root / name).write_text("print('secret')\n")
    elif problem == "branch":
        core["files"][CORE].pop("missing_branches")
    elif problem == "totals":
        core["totals"]["num_branches"] += 1
    elif problem == "line":
        core["files"][CORE]["missing_lines"] = [100]
    else:
        arguments = ("--run-url", 'javascript:alert("x")')
    assert invoke(*arguments) == 2
    assert not output.exists()


@pytest.mark.parametrize("container", [False, True])
def test_refuses_tracked_symlinks(site, tmp_path, container):
    root, output, _, _, invoke = site
    source = root / CORE
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / source.name).write_text("print('secret')\n")
    source.unlink()
    if container:
        source.parent.rmdir()
        source.parent.symlink_to(outside, target_is_directory=True)
    else:
        source.symlink_to(outside / source.name)
    assert invoke() == 2
    assert not output.exists()


def test_uses_coverage_policy_counts_without_inventing_arcs(site):
    _, output, _, reports, invoke = site
    core = reports["core"]["files"][CORE]
    # Coverage.py counts waived branches while omitting them from its arc arrays.
    core["summary"]["covered_branches"] = 3
    core["summary"]["num_branches"] = 4
    reports["core"] = report({CORE: core})
    assert invoke() == 0
    overview = (output / "index.html").read_text(encoding="utf-8")
    assert "3/4 (75.0%)" in overview
    (link,) = re.findall(r'<a href="(files/[^"]+)">' + re.escape(CORE), overview)
    page = (output / link).read_text(encoding="utf-8")
    assert page.count("Taken ") == 1 and page.count("Untaken ") == 1


@pytest.mark.parametrize("duplicate", [False, True])
def test_combines_only_disjoint_tooling_reports(site, duplicate):
    _, output, _, reports, invoke = site
    extra = output.parent / "extra-tooling.json"
    evidence = (
        reports["tooling"]
        if duplicate
        else report(
            {
                UNMEASURED: file_report([1], [], [], [], []),
            }
        )
    )
    extra.write_text(json.dumps(evidence), encoding="utf-8")
    result = invoke("--tooling", str(output.parent / "tooling.json"), str(extra))
    if duplicate:
        assert result == 2 and not output.exists()
        return
    assert result == 0
    machine = json.loads((output / "coverage.json").read_text(encoding="utf-8"))
    tooling = machine["components"]["tooling"]
    assert set(tooling["files"]) == {TOOLING, UNMEASURED}
    assert tooling["unmeasured"] == []
    assert tooling["totals"]["covered_lines"] == 1
    assert tooling["totals"]["num_statements"] == 3
    assert tooling["totals"]["num_branches"] == 2


def test_validates_tooling_fixture_counts_without_publishing_them(site):
    root, output, inventory, reports, invoke = site
    fixture_path = "tools/ci/tests/tia_git_fixture.py"
    source = root / fixture_path
    source.parent.mkdir()
    source.write_text("fixture_marker = True\n", encoding="utf-8")
    inventory.write_bytes(inventory.read_bytes() + fixture_path.encode() + b"\0")
    tooling = reports["tooling"]["files"]
    tooling[fixture_path] = file_report([1], [], [], [], [])
    reports["tooling"] = report(tooling)
    assert invoke() == 0
    overview = (output / "index.html").read_text(encoding="utf-8")
    assert fixture_path not in overview
    machine = (output / "coverage.json").read_text(encoding="utf-8")
    assert fixture_path not in machine
    assert json.loads(machine)["components"]["tooling"]["totals"]["covered_lines"] == 0


def test_annotates_physical_lines_and_keeps_excluded_eof_metadata(site):
    root, output, _, reports, invoke = site
    source = 'first = "A\u2028B\u2029C\fD"\r\nsecond = 2\rthird = 3\n'
    (root / CORE).write_bytes(source.encode("utf-8"))
    reports["core"] = report({CORE: file_report([1], [2], [3, 4], [], [])})
    assert invoke() == 0
    overview = (output / "index.html").read_text(encoding="utf-8")
    (link,) = re.findall(r'<a href="(files/[^"]+)">' + re.escape(CORE), overview)
    page = (output / link).read_text(encoding="utf-8")
    assert 'id="L2" class="missed"' in page
    assert 'id="L3" class="excluded"' in page and 'id="L4"' not in page
    assert "<code>second = 2</code>" in page and "<code>third = 3</code>" in page
    machine = json.loads((output / "coverage.json").read_text(encoding="utf-8"))
    assert machine["components"]["core"]["files"][CORE]["excluded_lines"] == [3, 4]


def test_preserves_an_existing_output(site):
    _, output, _, _, invoke = site
    output.mkdir()
    sentinel = output / "index.html"
    sentinel.write_text("existing report\n")
    assert invoke() == 2
    assert sentinel.read_text() == "existing report\n"


@pytest.mark.parametrize(
    "evidence, reason",
    [
        (b'{"meta":{},"meta":{}}', "duplicate key"),
        (b'{"meta":{"branch_coverage":false}}', "must include branch coverage"),
        (b'{"meta":{"branch_coverage":true},"files":{}}', "has no files"),
    ],
)
def test_report_refuses_ambiguous_or_nonbranch_evidence(evidence, reason):
    from tools.ci.coverage_site import _report

    with pytest.raises(ValueError, match=reason):
        _report(evidence, "core", frozenset({CORE}))


@pytest.mark.parametrize(
    "field, value, reason",
    [
        ("executed_lines", [0], "invalid coverage line numbers"),
        ("executed_lines", [1, 1], "duplicate coverage line numbers"),
        ("executed_branches", [[1, 0]], "invalid coverage branch arcs"),
        ("executed_branches", [[1, -1], [1, -1]], "duplicate coverage branch arcs"),
        ("summary", dict.fromkeys(COUNTS, -1), "invalid coverage counts"),
    ],
)
def test_report_refuses_unusable_line_and_arc_counts(field, value, reason):
    from tools.ci.coverage_site import _report

    record = file_report([1], [], [], [[1, -1]], [])
    record[field] = value
    with pytest.raises(ValueError, match=reason):
        _report(json.dumps(report({CORE: record})).encode(), "core", frozenset({CORE}))
