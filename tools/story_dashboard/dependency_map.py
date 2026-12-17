"""Generate a local static dependency bundle from a pinned planning commit."""

import argparse
import ctypes
import os
import re
import subprocess
import sys
import tempfile
import textwrap
import xml.etree.ElementTree as ET
from pathlib import Path

from .dependency_graph import DependencyMap, project_dependencies
from .dependency_source import load_dependency_profile, read_dependency_snapshot

_SVG = "{http://www.w3.org/2000/svg}"
_COLORS = {
    "done": "#b7ecc8",
    "develop": "#b8dcff",
    "plan": "#ffe5a8",
    "blocked": "#ffbcbb",
    "on-hold": "#f7c9a9",
    "review": "#dcc4ff",
    "test": "#addfe0",
    "Unknown": "#dddddd",
}


def _metadata(graph):
    yield f"Planning commit {graph.commit}"
    yield f"Lifecycle cutoff {graph.cutoff.isoformat().replace('+00:00', 'Z')}"
    yield f"Profile {graph.profile_key}"
    yield f"SHA-256 {graph.profile_digest}"
    yield (
        f"Destination {graph.destination}"
        if graph.destination
        else "Private local reference only"
    )


def _labels(graph):
    coverage = {
        c.id: f"incoming {c.incoming} · outgoing {c.outgoing}" for c in graph.coverage
    }
    for n in graph.nodes:
        role = (
            "Epic"
            if n.id == graph.epic_id
            else "Child"
            if n.id in coverage
            else "External"
        )
        yield (
            n,
            f"#{n.id} · {n.state} · {role}",
            coverage.get(n.id, ""),
            _COLORS.get(n.state, "#eef0ff"),
        )


def _edges(graph):
    for edge in graph.displayed:
        yield edge, ""
    for edge, owner in graph.boundary.items():
        yield edge, f"Boundary within #{owner}" if owner else "Boundary"
    for edge in graph.gates:
        yield edge, "Epic gate"


def _path(ids):
    return " → ".join(f"#{i}" for i in ids)


def _literal(value):
    # Encode punctuation before Markdown parses tags, links, mentions or fences.
    return re.sub(r"[^\w .:-]|_", lambda m: f"&#{ord(m[0])};", value)


def _markdown(graph, audit):
    heading = "Dependency audit" if audit else "Dependency map"
    yield f"# {heading} for epic #{graph.epic_id}\n"
    for line in _metadata(graph):
        yield "- " + _literal(line)
    yield "\nDirect children and incident dependencies. Arrows run from prerequisite to dependent. Coverage describes admitted declarations only. Readiness is unknown.\n"
    if not audit:
        yield "```mermaid"
        yield "flowchart TB"
        for n, label, coverage, color in _labels(graph):
            suffix = f"<br/>{coverage}" if coverage else ""
            yield f'  n{n.id}["{label}{suffix}"]'
            yield f"  style n{n.id} fill:{color},color:#172333,stroke:#465366"
        for (a, b), kind in _edges(graph):
            tag = f'|"{kind}"|' if kind else ""
            yield f"  n{a} -->{tag} n{b}"
        yield "```\n"
        yield "[Graphviz diagram](dependency-map.svg) · [Audit](dependency-audit.md)\n"
    yield "## Stories and directional coverage\n"
    for n, label, coverage, _ in _labels(graph):
        title = _literal(n.title)
        if n.link:
            title = f"[{title}]({n.link})"
        yield f"- {label} · {title}" + (f" · {coverage}" if coverage else "")
    yield "\n## Displayed dependencies\n"
    for edge, kind in _edges(graph):
        yield f"- {kind or 'Internal'} {_path(edge)}"
    if audit:
        yield "\n## Omitted direct dependencies\n"
        for edge, path in graph.omitted.items():
            yield f"- {_path(edge)} via {_path(path)}"
        yield "\n## Reverse field discrepancies\n"
        for edge in graph.missing_reverse:
            yield f"- Missing reverse {_path(edge)}"
        for edge in graph.extra_reverse:
            yield f"- Extra reverse {_path(edge)}"
        for i in graph.unreadable_reverse:
            yield f"- Unreadable reverse #{i}"


def _render_dot(source: bytes) -> bytes:
    result = subprocess.run(
        ["dot", "-Tsvg"],
        input=source,
        capture_output=True,
        check=True,
        timeout=60,
    )
    return result.stdout


def _svg(graph):
    # Give dot inert layout text. Insert literal titles and destination only via XML.
    def layout(lines):
        return r"\n".join(re.sub(r'["\\&<>]', "M", line) for line in lines)

    metadata = list(_metadata(graph))
    dot = [
        "digraph dependencies {",
        "rankdir=TB",
        f'label="{layout(metadata)}"',
        'node [shape=box style=filled fontname="sans-serif"]',
    ]
    nodes = {}
    for n, label, coverage, color in _labels(graph):
        if re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]", n.title):
            raise ValueError("invalid title")
        lines = [label, *textwrap.wrap(n.title, width=44)] + (
            [coverage] if coverage else []
        )
        nodes[f"n{n.id}"] = lines, n.link
        dot.append(f'n{n.id} [label="{layout(lines)}" fillcolor="{color}"]')
    entries = set(graph.children).difference(b for _, b in graph.displayed)
    if entries:
        dot.append("{ rank=same; " + " ".join(f"n{i}" for i in sorted(entries)) + " }")
    edges = {}
    for (a, b), kind in _edges(graph):
        edge = f"n{a}->n{b}"
        edges[edge] = kind
        dot.append(f'{edge} [label="{kind}"' + (" style=dashed" if kind else "") + "]")
    dot.append("}")
    root = ET.fromstring(_render_dot("\n".join(dot).encode()))
    if root.tag != _SVG + "svg":
        raise ValueError("invalid diagram")

    def populate(group, lines):
        for text, line in zip(group.findall(_SVG + "text"), lines, strict=True):
            text.text = line

    graphs = root.findall(f"{_SVG}g[@class='graph']")
    if len(graphs) != 1:
        raise ValueError("missing graph")
    populate(graphs[0], metadata)
    for group in graphs[0].findall(_SVG + "g"):
        name = group.findtext(_SVG + "title")
        if group.get("class") == "node":
            lines, link = nodes.pop(name)
            populate(group, lines)
            if link:
                anchor = ET.Element(_SVG + "a", href=link)
                anchor.extend(list(group))
                group[:] = [anchor]
        elif group.get("class") == "edge":
            kind = edges.pop(name)
            populate(group, [kind] if kind else [])
        else:
            raise ValueError("unexpected group")
    if nodes or edges:
        raise ValueError("incomplete graph")
    ET.register_namespace("", _SVG[1:-1])
    svg = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    ET.fromstring(svg)
    return svg


def _publish(stage, output):
    """Move a complete directory without replacing even a racing empty directory."""
    if os.name == "nt":
        stage.rename(output)
        return
    libc = ctypes.CDLL(None, use_errno=True)
    src, dst = os.fsencode(stage), os.fsencode(output)
    if sys.platform == "darwin":
        result = libc.renamex_np(src, dst, 4)  # RENAME_EXCL
    elif sys.platform.startswith("linux") and hasattr(libc, "renameat2"):
        result = libc.renameat2(-100, src, -100, dst, 1)  # AT_FDCWD, RENAME_NOREPLACE
    else:
        raise OSError("exclusive directory rename unavailable")
    if result:
        err = ctypes.get_errno()
        raise OSError(err, os.strerror(err))


def write_bundle(graph: DependencyMap, output: Path):
    if os.path.lexists(output):
        raise FileExistsError(output)

    def markdown(audit):
        return ("\n".join(_markdown(graph, audit)) + "\n").encode()

    files = {
        "dependency-map.md": markdown(False),
        "dependency-map.svg": _svg(graph),
        "dependency-audit.md": markdown(True),
    }
    _stage_bundle(files, output)


def _stage_bundle(files: dict[str, bytes], output: Path):
    """Write and verify only the three fixed artifacts before exclusive publication."""
    if set(files) != {"dependency-map.md", "dependency-map.svg", "dependency-audit.md"}:
        raise ValueError("invalid bundle inventory")
    with tempfile.TemporaryDirectory(dir=output.parent) as folder:
        stage = Path(folder)
        for name, data in files.items():
            (stage / name).write_bytes(data)
        if {p.name: p.read_bytes() for p in stage.iterdir()} != files:
            raise OSError("incomplete bundle")
        _publish(stage, output)


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        raise ValueError("invalid arguments")


def main(argv=None):
    parser = _Parser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--epic", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--visibility-profile", required=True)
    parser.add_argument("--attachment-destination")
    try:
        args = parser.parse_args(argv)
        profile = load_dependency_profile(
            args.repo, args.commit, args.visibility_profile, args.attachment_destination
        )
        snapshot = read_dependency_snapshot(args.repo, args.commit, profile)
        write_bundle(project_dependencies(snapshot, args.epic), args.output)
    except (ValueError, OSError, KeyError, ET.ParseError, subprocess.SubprocessError):
        print("Dependency map unavailable.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
