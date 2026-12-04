"""Render separate Coverage.py reports for an exact public source checkout."""

import argparse
import io
import json
import re
import sys
import tokenize
from collections import Counter, defaultdict
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from hashlib import sha256
from html import escape
from pathlib import Path, PurePosixPath
from posixpath import commonpath

from tools.ci.file_check_filesystem import FileCheckFilesystem

_SCOPES = {
    "core": ("Core", ("packages/aitm-core/src/aitm_core/",)),
    "usage": ("Usage", ("packages/aitm-usage/src/aitm_usage/",)),
    "tooling": (
        "Tooling",
        ("tools/ci/", "tools/board_sync/", "tools/story_dashboard/"),
    ),
}
_TEST_SCOPES = {
    "core": "Core Linux unit tests",
    "usage": "Usage full Linux trunk CI suite",
    "tooling": "CI helper tests from Linux trunk CI, plus board and dashboard tests",
}
_HELPER_FIXTURES = {
    "tools/ci/tests/tia_git_fixture.py",
    "tools/ci/tests/tia_local_fixture.py",
}
_COUNTS = (
    "covered_lines",
    "num_statements",
    "missing_lines",
    "excluded_lines",
    "covered_branches",
    "missing_branches",
    "num_branches",
)
_RUN_URL = re.compile(
    r"https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)/actions/runs/[1-9][0-9]*"
    r"(?:/attempts/[1-9][0-9]*)?"
)
_COMMIT = re.compile(r"[0-9a-f]{40}(?:[0-9a-f]{24})?")
_STYLE = """
:root {
  color-scheme: light dark; font: 100%/1.5 system-ui, sans-serif;
  --surface: #f2f5f9; --border: #667082; --ink: #172033; --paper: #fff;
  --accent: #1459a5; --good: #def5e9; --bad: #ffe3e0; --warn: #fff0bf;
  --high-bar: #167447; --mid-bar: #956100; --low-bar: #ba3b38;
}
@media (prefers-color-scheme: dark) {
  :root {
    --surface: #202a3a; --border: #a0adbe; --ink: #edf1f7; --paper: #141c28;
    --accent: #a7ccff; --good: #183629; --bad: #482323; --warn: #463614;
    --high-bar: #6cd6a0; --mid-bar: #fac85e; --low-bar: #ff9690;
  }
}
body { margin: 0; background: var(--paper); color: var(--ink); }
main { max-width: 80rem; margin: auto; padding: 1.5rem clamp(1rem, 4vw, 3rem) 3rem; }
a { color: var(--accent); text-underline-offset: .15em; }
:is(a, input, button):focus-visible { outline: .15rem solid var(--accent); outline-offset: .15rem; }
h1 { font-size: clamp(1.7rem, 4vw, 2.7rem); margin: .4rem 0 .6rem; overflow-wrap: anywhere; }
h2 { margin: 2rem 0 .25rem; }
p { margin: .4rem 0 1rem; }
code { font-family: ui-monospace, monospace; }
nav ul, .metrics, .legend { display: flex; flex-wrap: wrap; list-style: none; gap: .6rem 1.25rem; padding: 0; }
.commit { overflow-wrap: anywhere; }
.scroll { max-width: 100%; overflow-x: auto; }
table { border-collapse: collapse; width: 100%; }
caption { text-align: left; padding: .4rem 0; }
th, td { text-align: left; padding: .5rem .75rem; border-bottom: 1px solid var(--border); }
thead { background: var(--surface); }
.paths a, .paths span { overflow-wrap: anywhere; }
.paths td + td { white-space: nowrap; font-variant-numeric: tabular-nums; }
.paths button { cursor: pointer; font: inherit; color: inherit; background: none; border: 0; padding: 0; }
[data-sort-column] button::after { content: "↕" / ""; margin-left: .4em; }
[aria-sort="ascending"] button::after { content: "↑" / ""; }
[aria-sort="descending"] button::after { content: "↓" / ""; }
.coverage-value { display: inline-flex; align-items: center; gap: .55em; white-space: nowrap; }
.coverage-bar { display: inline-block; width: 4em; height: .55em; box-sizing: border-box;
  overflow: hidden; border: 1px solid var(--border); border-radius: .25em; background: var(--surface); }
.coverage-bar span { display: block; height: 100%; background: currentColor; }
.coverage-bar.high { color: var(--high-bar); }
.coverage-bar.mid { color: var(--mid-bar); }
.coverage-bar.low { color: var(--low-bar); }
.breadcrumbs { margin: .5rem 0 1rem; overflow-wrap: anywhere; }
label { display: block; font-weight: 600; }
input { box-sizing: border-box; font: inherit; width: min(100%, 28rem); padding: .35rem .55rem; }
.source :is(th, td) { padding: .2rem .5rem; }
.source td.code { white-space: pre; width: 100%; tab-size: 4; }
tr.covered, .legend .covered { background: var(--good); }
tr.missed, .legend .missed { background: var(--bad); }
tr.partial, .legend .partial { background: var(--warn); }
tr.excluded, .legend .excluded { background: var(--surface); }
.source tr:target { outline: .15rem solid var(--accent); outline-offset: -.15rem; }
.source td:last-child { white-space: nowrap; font-size: .85rem; }
.badge { display: inline-block; padding: .08rem .4rem; border: 1px solid var(--border); border-radius: .35rem; }
.skip { position: absolute; left: .5rem; top: .5rem; background: var(--paper); padding: .4rem; }
.skip:not(:focus) { transform: translateY(-200%); }
"""
_SEARCH = """
const control = document.getElementById("search-control");
const query = document.getElementById("search");
const status = document.getElementById("search-status");
const rows = Array.from(document.querySelectorAll("tr[data-path]"));
control.hidden = false;
query.addEventListener("input", () => {
  const filter = query.value.trim().toLowerCase();
  let matched = 0;
  for (const row of rows) {
    const visible = row.dataset.path.toLowerCase().includes(filter);
    row.hidden = !visible;
    if (visible) matched += 1;
  }
  status.textContent = filter ? matched + " matching files" : "";
});
"""
_SORT = """
for (const table of document.querySelectorAll("table.paths")) {
  const headers = Array.from(table.querySelectorAll("[data-sort-column]"));
  const body = table.tBodies[0];
  const original = Array.from(body.rows);
  for (const header of headers) {
    const button = header.querySelector("button");
    header.querySelector("span").hidden = true;
    button.hidden = false;
    button.addEventListener("click", () => {
      const ascending = header.getAttribute("aria-sort") !== "ascending";
      for (const other of headers) other.removeAttribute("aria-sort");
      header.setAttribute("aria-sort", ascending ? "ascending" : "descending");
      const score = row => row.cells[header.cellIndex].dataset.coverage;
      const sorted = original.slice().sort((a, b) => {
        const left = score(a);
        const right = score(b);
        if (!left || !right) return Number(!left) - Number(!right);
        return (Number(left) - Number(right)) * (ascending ? 1 : -1);
      });
      body.append(...sorted);
    });
  }
}
"""


@dataclass(frozen=True)
class FileCoverage:
    executed: frozenset[int]
    missing: frozenset[int]
    excluded: frozenset[int]
    taken: frozenset[tuple[int, int]]
    missed: frozenset[tuple[int, int]]
    summary: Mapping[str, int]


class ReportFilesystem:
    """Read explicit evidence and confined source and write a fresh report."""

    def __init__(self) -> None:
        self.sources = FileCheckFilesystem()

    def input(self, path: Path) -> bytes:
        absolute = path.absolute()
        return self.sources.read_regular(
            Path(absolute.anchor), absolute.relative_to(absolute.anchor)
        )

    def source(self, root: Path, name: str) -> str:
        absolute = root.absolute()
        raw = self.sources.read_regular(
            Path(absolute.anchor),
            absolute.relative_to(absolute.anchor) / name,
        )
        encoding, _ = tokenize.detect_encoding(io.BytesIO(raw).readline)
        return raw.decode(encoding)

    def publish(self, output: Path, pages: Mapping[str, str]) -> None:
        absolute = output.absolute()
        if absolute.parent.resolve(strict=True) != absolute.parent:
            raise ValueError("report output parent must be a physical directory")
        absolute.mkdir()
        (absolute / "files").mkdir()
        (absolute / "directories").mkdir()
        for name, page in pages.items():
            with (absolute / name).open("x", encoding="utf-8", newline="\n") as stream:
                stream.write(page)


def _path(name: str) -> str:
    if (
        not isinstance(name, str)
        or not name
        or name.startswith("/")
        or "\\" in name
        or any(ord(char) < 32 or ord(char) == 127 for char in name)
        or any(part in ("", ".", "..") for part in name.split("/"))
    ):
        raise ValueError("invalid coverage or inventory path")
    return name


def _scope(name: str, scope: str) -> bool:
    return (
        name.startswith(_SCOPES[scope][1])
        and PurePosixPath(name).suffix == ".py"
        and not {"tests", "fixtures", "native-tests"} & set(name.split("/")[:-1])
    )


def _inventory(raw: bytes) -> frozenset[str]:
    if not raw.endswith(b"\0"):
        raise ValueError("expected a NUL-terminated tracked-file inventory")
    entries = raw[:-1].decode("utf-8").split("\0")
    paths = frozenset(map(_path, entries))
    if len(paths) != len(entries):
        raise ValueError("duplicate tracked inventory path")
    return paths


def _unique_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate key in coverage evidence")
    return result


def _lines(values) -> frozenset[int]:
    if not isinstance(values, list) or any(
        type(line) is not int or line <= 0 for line in values
    ):
        raise ValueError("invalid coverage line numbers")
    result = frozenset(values)
    if len(result) != len(values):
        raise ValueError("duplicate coverage line numbers")
    return result


def _arcs(values) -> frozenset[tuple[int, int]]:
    if not isinstance(values, list) or any(
        not isinstance(arc, list)
        or len(arc) != 2
        or any(type(line) is not int for line in arc)
        or arc[0] <= 0
        or arc[1] == 0
        for arc in values
    ):
        raise ValueError("invalid coverage branch arcs")
    result = frozenset((start, end) for start, end in values)
    if len(result) != len(values):
        raise ValueError("duplicate coverage branch arcs")
    return result


def _counts(summary) -> dict[str, int]:
    result = {field: summary[field] for field in _COUNTS}
    if any(type(value) is not int or value < 0 for value in result.values()):
        raise ValueError("invalid coverage counts")
    return result


def _record(data) -> FileCoverage:
    executed, missing, excluded = (
        _lines(data[field])
        for field in ("executed_lines", "missing_lines", "excluded_lines")
    )
    taken, missed = (
        _arcs(data[field]) for field in ("executed_branches", "missing_branches")
    )
    summary = _counts(data["summary"])
    covered = executed - excluded
    # Coverage.py can include waived branches in its totals without an arc
    # record. Executed arcs to excluded destinations are outside that total.
    counted_taken = sum(end not in excluded for _, end in taken)
    if (
        summary["covered_lines"] != len(covered)
        or summary["num_statements"] != len(covered) + len(missing)
        or summary["missing_lines"] != len(missing)
        or summary["excluded_lines"] != len(excluded)
        or summary["missing_branches"] != len(missed)
        or summary["num_branches"] != summary["covered_branches"] + len(missed)
        or counted_taken > summary["covered_branches"]
        or missing & (executed | excluded)
        or taken & missed
    ):
        raise ValueError("coverage counts disagree with the line or branch evidence")
    return FileCoverage(executed, missing, excluded, taken, missed, summary)


def _report(raw: bytes, scope: str, inventory: frozenset[str]):
    evidence = json.loads(raw, object_pairs_hook=_unique_object)
    if evidence["meta"]["branch_coverage"] is not True:
        raise ValueError(f"{scope} report must include branch coverage")
    files = evidence["files"]
    if not isinstance(files, dict) or not files:
        raise ValueError(f"{scope} report has no files")
    records = {}
    totals = Counter()
    input_totals = Counter()
    for original, value in files.items():
        name = _path(original)
        if scope == "usage" and name.startswith("src/aitm_usage/"):
            name = f"packages/aitm-usage/{name}"
        if scope == "tooling" and name in _HELPER_FIXTURES and name in inventory:
            # Existing helper evidence includes these test inputs in its totals.
            input_totals.update(_record(value).summary)
            continue
        if not _scope(name, scope) or name not in inventory or name in records:
            raise ValueError(f"{scope} report refers to an unexpected source path")
        record = _record(value)
        records[name] = record
        totals.update(record.summary)
    input_totals.update(totals)
    if _counts(evidence["totals"]) != input_totals:
        raise ValueError(f"{scope} coverage totals disagree with its files")
    if not records:
        raise ValueError(f"{scope} report has no production source files")
    return records, totals


def _combine_tooling(reports, inventory):
    records = {}
    totals = Counter()
    for report in reports:
        files, counts = _report(report, "tooling", inventory)
        if records.keys() & files.keys():
            raise ValueError("tooling reports contain overlapping source files")
        records.update(files)
        totals.update(counts)
    return records, totals


def _coverage_value(covered: int, total: int, empty: str) -> tuple[str, str]:
    if not total:
        return "", empty
    percentage = 100 * covered / total
    band = "low" if percentage < 50 else "mid" if percentage < 80 else "high"
    return str(percentage), (
        '<span class="coverage-value">'
        f'<span class="coverage-bar {band}" aria-hidden="true">'
        f'<span style="width:{percentage:.1f}%"></span></span>'
        f"{covered}/{total} ({covered / total:.1%})</span>"
    )


def _metrics(summary: Mapping[str, int] | None) -> tuple[tuple[str, str], ...]:
    if summary is None:
        return (("", "Not measured"),) * 2
    return (
        _coverage_value(
            summary["covered_lines"], summary["num_statements"], "No statements"
        ),
        _coverage_value(
            summary["covered_branches"], summary["num_branches"], "No branches"
        ),
    )


def _filename(name: str) -> str:
    return f"files/{sha256(name.encode('utf-8')).hexdigest()}.html"


def _directory_name(scope: str, parts: tuple[str, ...]) -> str:
    key = "/".join((scope, *parts)).encode("utf-8")
    return f"directories/{sha256(key).hexdigest()}.html"


def _scope_root(scope: str) -> PurePosixPath:
    return PurePosixPath(commonpath(_SCOPES[scope][1]))


def _totals(summary: Mapping[str, int] | None) -> str:
    (_, lines), (_, branches) = _metrics(summary)
    return (
        f'<ul class="metrics"><li>Lines <strong>{lines}</strong></li>'
        f"<li>Branches <strong>{branches}</strong></li></ul>"
    )


def _coverage_row(title: str, summary: Mapping[str, int] | None, attributes="") -> str:
    cells = "".join(
        f'<td data-coverage="{number}">{label}</td>'
        for number, label in _metrics(summary)
    )
    return f'<tr{attributes}><th scope="row">{title}</th>{cells}</tr>'


def _coverage_table(rows: list[str], caption: str, label: str) -> str:
    headers = "".join(
        f'<th scope="col" data-sort-column><span>{metric}</span>'
        f'<button type="button" hidden>{metric}</button></th>'
        for metric in ("Lines", "Branches")
    )
    return (
        '<div class="scroll"><table class="paths">'
        f'<caption>{caption}</caption><thead><tr><th scope="col">{label}</th>{headers}'
        f"</tr></thead><tbody>{''.join(rows)}</tbody></table></div>"
    )


def _file_link(name: str, label: str, file: FileCoverage | None, prefix="") -> str:
    return (
        f'<a href="{prefix}{_filename(name)}">{escape(label)}</a>'
        if file is not None
        else f"<span>{escape(label)}</span>"
    )


def _breadcrumbs(scope: str, parts: tuple[str, ...], *, is_directory=False) -> str:
    label = _SCOPES[scope][0]
    links = [f'<a href="../index.html#{scope}">{label}</a>']
    if is_directory and not parts:
        links.append('<span aria-current="page">Directories</span>')
    else:
        links.append(f'<a href="../{_directory_name(scope, ())}">Directories</a>')
        for depth, part in enumerate(parts, 1):
            text = escape(part)
            if is_directory and depth == len(parts):
                links.append(f'<span aria-current="page">{text}</span>')
            else:
                href = _directory_name(scope, parts[:depth])
                links.append(f'<a href="../{href}">{text}</a>')
    return (
        '<nav class="breadcrumbs" aria-label="Coverage breadcrumbs">'
        + " / ".join(links)
        + "</nav>"
    )


@dataclass
class DirectoryCoverage:
    children: set[str]
    files: list[str]
    totals: Counter[str]
    measured: int = 0
    unmeasured: int = 0

    @property
    def caption(self) -> str:
        return f"{self.measured} measured · {self.unmeasured} unmeasured"

    @property
    def summary(self) -> Mapping[str, int] | None:
        return self.totals if self.measured else None


def _directory_pages(scope, inventory, files):
    root = _scope_root(scope)
    directories = defaultdict(lambda: DirectoryCoverage(set(), [], Counter()))
    directories[()]  # Include the component landing page even for an empty inventory.
    for name in sorted(path for path in inventory if _scope(path, scope)):
        parts = PurePosixPath(name).relative_to(root).parts[:-1]
        file = files.get(name)
        for depth in range(len(parts) + 1):
            directory = directories[parts[:depth]]
            if depth == len(parts):
                directory.files.append(name)
            else:
                directory.children.add(parts[depth])
            if file is None:
                directory.unmeasured += 1
            else:
                directory.measured += 1
                directory.totals.update(file.summary)

    for parts, directory in directories.items():
        rows = []
        for child in sorted(directory.children):
            child_parts = (*parts, child)
            link = f'<a href="../{_directory_name(scope, child_parts)}">{escape(child)}/</a>'
            rows.append(_coverage_row(link, directories[child_parts].summary))
        for name in directory.files:
            file = files.get(name)
            link = _file_link(name, PurePosixPath(name).name, file, "../")
            rows.append(_coverage_row(link, file.summary if file else None))
        heading = "/".join(parts) if parts else f"{_SCOPES[scope][0]} directories"
        yield (
            _directory_name(scope, parts),
            _page(
                heading,
                _breadcrumbs(scope, parts, is_directory=True)
                + f"<h1>{escape(heading)}</h1>"
                + _totals(directory.summary)
                + _coverage_table(rows, directory.caption, "Directory or file")
                + f"<script>{_SORT}</script>",
            ),
        )


def _page(title: str, body: str) -> str:
    return (
        '<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f"<title>{escape(title)}</title><style>{_STYLE}</style></head>"
        '<body><a class="skip" href="#main">Skip to report</a>'
        f'<main id="main">{body}</main></body></html>\n'
    )


def _public_data(provenance, groups, inventory) -> str:
    components = {}
    for scope, (files, totals) in groups.items():
        components[scope] = {
            "test_scope": _TEST_SCOPES[scope],
            "totals": dict(totals),
            "unmeasured": sorted(
                name for name in inventory - files.keys() if _scope(name, scope)
            ),
            "files": {
                name: {
                    "summary": record.summary,
                    "executed_lines": sorted(record.executed),
                    "missing_lines": sorted(record.missing),
                    "excluded_lines": sorted(record.excluded),
                    "executed_branches": sorted(record.taken),
                    "missing_branches": sorted(record.missed),
                }
                for name, record in files.items()
            },
        }
    return (
        json.dumps(
            {
                "schema": "aitm.coverage-site/v1",
                "provenance": provenance,
                "components": components,
            },
            sort_keys=True,
            separators=(",", ":"),
        )
        + "\n"
    )


def _overview(provenance, groups, inventory):
    sections = []
    for scope, (files, totals) in groups.items():
        label = _SCOPES[scope][0]
        missing = 0
        rows = []
        for name in sorted(name for name in inventory if _scope(name, scope)):
            record = files.get(name)
            if record is None:
                missing += 1
            rows.append(
                _coverage_row(
                    _file_link(name, name, record),
                    record.summary if record else None,
                    f' data-path="{escape(name)}"',
                )
            )
        statuses = f"{len(files)} measured · {missing} unmeasured"
        sections.append(
            f'<section aria-labelledby="{scope}"><h2 id="{scope}">{label}</h2>'
            f"<p>{_TEST_SCOPES[scope]}</p>"
            f'<p><a href="{_directory_name(scope, ())}">Browse {label} directories</a></p>'
            + _totals(totals if files else None)
            + _coverage_table(rows, statuses, "File")
            + "</section>"
        )
    navigation = "".join(
        f'<li><a href="#{scope}">{label}</a></li>'
        for scope, (label, _) in _SCOPES.items()
    )
    return _page(
        "AITM coverage",
        "<h1>AITM coverage</h1>"
        f'<p class="commit">Commit <code>{provenance["commit"]}</code></p>'
        f'<p>Generated <time datetime="{provenance["generated_at"]}">'
        f"{provenance['generated_at']}</time></p>"
        f'<p><a href="{escape(provenance["report_run_url"])}">Report run</a> · '
        f'<a href="{escape(provenance["source_run_url"])}">Source CI run</a> · '
        '<a href="coverage.json">Coverage JSON</a></p>'
        f'<nav aria-label="Packages"><ul>{navigation}</ul></nav>'
        '<div id="search-control" hidden><label for="search">Find a file</label>'
        '<input id="search" type="search" autocomplete="off">'
        '<p id="search-status" role="status"></p></div>'
        + "".join(sections)
        + f"<script>{_SEARCH}{_SORT}</script>",
    )


def _destinations(arcs: frozenset[tuple[int, int]]) -> dict[int, list[int]]:
    result = defaultdict(list)
    for start, end in sorted(arcs):
        result[start].append(end)
    return dict(result)


def _branch_links(label: str, values: list[int]) -> str:
    targets = [
        f'<a href="#L{line}">{line}</a>' if line > 0 else "Exit" for line in values
    ]
    return f"{label} {', '.join(targets)}"


def _file_page(scope: str, name: str, source: str, coverage: FileCoverage) -> str:
    lines = [line.removesuffix("\n") for line in io.StringIO(source, newline=None)]
    last = len(lines)
    excluded_end = last
    # Coverage.py can include an excluded suite's EOF boundary as a line.
    if last in coverage.excluded and source.endswith(("\n", "\r")):
        excluded_end += 1
    if (
        any(line > last for line in coverage.executed | coverage.missing)
        or any(line > excluded_end for line in coverage.excluded)
        or any(
            first > last or abs(second) > last
            for first, second in coverage.taken | coverage.missed
        )
    ):
        raise ValueError("coverage references a line outside its tracked source")
    taken, missed = _destinations(coverage.taken), _destinations(coverage.missed)
    rows = []
    for number, line in enumerate(lines, start=1):
        state, label = "", ""
        if number in coverage.excluded:
            state, label = "excluded", "Excluded"
        elif number in coverage.missing:
            state, label = "missed", "Missed"
        elif number in coverage.executed:
            if number in missed:
                state, label = "partial", "Partial branch"
            else:
                state, label = "covered", "Covered"
        labels = [label] if label else []
        if number in taken:
            labels.append(_branch_links("Taken", taken[number]))
        if number in missed:
            labels.append(_branch_links("Untaken", missed[number]))
        rows.append(
            f'<tr id="L{number}" class="{state}">'
            f'<th scope="row"><a href="#L{number}" aria-label="Line {number}">{number}</a></th>'
            f'<td class="code"><code>{escape(line, quote=False)}</code></td>'
            f"<td>{' · '.join(labels)}</td></tr>"
        )
    page = escape(name)
    parts = PurePosixPath(name).relative_to(_scope_root(scope)).parts
    return _page(
        name,
        _breadcrumbs(scope, parts[:-1])
        + f"<h1>{page}</h1>"
        + _totals(coverage.summary)
        + '<ul class="legend" aria-label="Line status">'
        '<li class="badge covered">Covered</li><li class="badge missed">Missed</li>'
        '<li class="badge partial">Partial branch</li><li class="badge excluded">Excluded</li>'
        '</ul><div class="scroll"><table class="source"><caption>Annotated source</caption>'
        '<thead><tr><th scope="col">Line</th><th scope="col">Source</th>'
        '<th scope="col">Coverage</th></tr></thead>'
        f"<tbody>{''.join(rows)}</tbody></table></div>",
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("root", "output", "inventory", "core", "usage"):
        parser.add_argument(f"--{option}", required=True, type=Path)
    parser.add_argument("--tooling", nargs="+", required=True, type=Path)
    for option in ("sha", "run-url", "source-run-url"):
        parser.add_argument(f"--{option}", required=True)
    args = parser.parse_args(argv)
    try:
        if not _COMMIT.fullmatch(args.sha):
            raise ValueError("expected the full report source commit")
        for url in (args.run_url, args.source_run_url):
            match = _RUN_URL.fullmatch(url)
            if not match or any(part in (".", "..") for part in match.groups()):
                raise ValueError("expected a public GitHub Actions run URL")
        filesystem = ReportFilesystem()
        inventory = _inventory(filesystem.input(args.inventory))
        groups = {
            "core": _report(filesystem.input(args.core), "core", inventory),
            "usage": _report(filesystem.input(args.usage), "usage", inventory),
            "tooling": _combine_tooling(
                (filesystem.input(path) for path in args.tooling), inventory
            ),
        }
        provenance = {
            "commit": args.sha,
            "report_run_url": args.run_url,
            "source_run_url": args.source_run_url,
            "generated_at": datetime.now(UTC)
            .isoformat(timespec="seconds")
            .replace("+00:00", "Z"),
        }
        pages = {
            "index.html": _overview(provenance, groups, inventory),
            "coverage.json": _public_data(provenance, groups, inventory),
        }
        for scope, (records, _) in groups.items():
            pages.update(_directory_pages(scope, inventory, records))
            for name, record in records.items():
                pages[_filename(name)] = _file_page(
                    scope, name, filesystem.source(args.root, name), record
                )
        filesystem.publish(args.output, pages)
    except (OSError, ValueError, SyntaxError, LookupError, TypeError) as error:
        print(f"coverage report: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
