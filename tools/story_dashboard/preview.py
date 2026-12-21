"""Build a private offline M6 preview. Never fetch or serve content."""

import argparse
import json
import re
import subprocess
import sys
import tempfile
from html import escape
from pathlib import Path
from string import Template

from . import preview_data as data
from .evidence import _Git
from .filesystem import DashboardFilesystem
from .preview_data import _check, _sha, _utc
from .preview_io import locked_channel
from .snapshot import _canonical, atomic_write, external_output_path

_FS = DashboardFilesystem()
_LABELS = {
    "actual": "Actual",
    "working_wall": "Working wall",
    "owner_wait": "Owner wait",
    "inclusive_cost": "Cost",
    "direct_actual": "Direct Actual",
    "descendant_actual": "Descendant Actual",
    "direct_owner_wait": "Direct owner wait",
    "direct_cost": "Direct Cost",
    "all_phase_elapsed": "All-phase elapsed",
    "implementation_elapsed": "Implementation elapsed",
    "all_phase_age": "All-phase age",
    "implementation_age": "Implementation age",
}


def _metric_card(key, m):
    coverage = m["coverage"]
    reason = " · ".join(escape(label) for label in m["reasons"])
    value = m["value"]
    if value is None:
        display = escape(m["reasons"][0])
    elif m["unit"] == "ms":
        display = f"{value:,} ms"
    else:
        display = escape(value) + " USD"
    subtotal = (
        "Recorded subtotal" if value is not None and coverage == "partial" else ""
    )
    pending = "Pending response" if m["pending"] else ""
    basis = escape(m["basis"] or "")
    evidence = escape(m["evidence_through_utc"] or "No evidence time")
    verified = escape(m["last_verified_at_utc"] or "Not yet verified")
    scope = (
        "Inclusive"
        if key in ("actual", "working_wall", "owner_wait", "inclusive_cost")
        else "Story"
    )
    return f"""<article>
    <header><h3>{_LABELS[key]}</h3><span class="{escape(coverage)}">{escape(coverage.title())}</span></header>
    <strong>{display}</strong><small>{" · ".join(filter(None, (subtotal, pending, basis)))}</small>
    <details><summary>{scope} evidence</summary>
    <p>{reason or "No reported gaps"}</p>
    <dl><dt>Evidence through</dt><dd>{evidence}</dd>
    <dt>Last verified</dt><dd>{verified}</dd></dl></details></article>"""


def _render(obj, hours):
    (story,) = obj["stories"]
    synthetic = obj["visibility"] == "synthetic"
    _check(obj["visibility"] in ("synthetic", "local-review"))
    _check(
        obj["repository"] == data.REPOSITORY
        and synthetic == (obj["reader_sha"] is None)
    )
    url = data.issue_url(
        story["id"],
        obj["reader_sha"],
        obj["planning_sha"],
        story["url"] if synthetic else None,
    )
    _check(story["url"] == url)
    label = f"Issue #{story['id']}"
    issue = f'<a href="{escape(url)}" rel="noreferrer">{label}</a>' if url else label
    template = Template(_FS.load_utf8(Path(__file__).with_name("preview.html")))
    cards = [_metric_card(key, story["metrics"][key]) for key in _LABELS]
    return template.substitute(
        title=escape(story["title"]),
        state=escape(story["state"].title()),
        issue=issue,
        visibility=escape(obj["visibility"]),
        pin=escape(obj["planning_sha"]),
        built=escape(obj["built_at_utc"]),
        cutoff=escape(obj["as_of_utc"]),
        timing=escape(obj["timing_through_utc"] or "No evidence time"),
        usage=escape(obj["usage_through_utc"] or "No evidence time"),
        hours=str(hours),
        summary="".join(cards[:4]),
        details="".join(cards[4:]),
    ).encode()


def _channel(obj):
    synthetic = obj["visibility"] == "synthetic"
    return {
        "visibility": obj["visibility"],
        **({"synthetic_issue_url": obj["stories"][0]["url"]} if synthetic else {}),
        "repository": obj["repository"],
        "project": obj["project"],
        "reader": obj["reader_sha"],
        "report": "fixture" if synthetic else "unselected",
        "rate_basis": "api-equivalent" if synthetic else None,
    }


def _bundle(obj, hours):
    _check(type(hours) is int and hours > 0)
    files = {"preview.json": _canonical(obj), "index.html": _render(obj, hours)}
    manifest = {
        key: obj[key]
        for key in (
            "planning_sha",
            "as_of_utc",
            "verification_pin",
            "builder_sha",
            "built_at_utc",
        )
    }
    manifest.update(
        schema="aitm.m6-preview-manifest/v1",
        channel=_channel(obj),
        freshness_hours=hours,
        files={name: _sha(raw) for name, raw in files.items()},
    )
    files["manifest.json"] = _canonical(manifest)
    return files


def _advance(prior, new, identical, git):
    _check(_channel(prior) == _channel(new))
    old_pin = prior["planning_sha"]
    new_pin = new["planning_sha"]
    _check(all(re.fullmatch("[0-9a-f]{40}", pin) for pin in (old_pin, new_pin)))
    old_time = _utc(prior["as_of_utc"])
    new_time = _utc(new["as_of_utc"])
    _check(new_time >= old_time)
    if old_pin != new_pin:
        git.run("merge-base", "--is-ancestor", old_pin, new_pin)
    elif old_time == new_time:
        _check(identical)
        return False
    return True


def _read(path):
    return _FS.read_prospective(path, 2_000_000)


def _verify(directory, identity):
    _check(not directory.is_symlink())
    _check(
        {p.name for p in directory.iterdir()}
        == {"manifest.json", "preview.json", "index.html"}
    )
    raw = _read(directory / "manifest.json")
    _check(_sha(raw) == identity)
    manifest = json.loads(raw)
    obj = json.loads(_read(directory / "preview.json"))
    _check(obj["schema"] == "aitm.m6-preview/v1")
    _check(_utc(obj["as_of_utc"]) <= _utc(obj["built_at_utc"]))
    _check(re.fullmatch("[0-9a-f]{40}", obj["builder_sha"]))
    for name, expected in _bundle(obj, manifest["freshness_hours"]).items():
        _check(_read(directory / name) == expected)
    return obj


def _prior(directory):
    pointer = directory / "current.json"
    if not pointer.exists() and not pointer.is_symlink():
        return None
    raw = _read(pointer)
    value = json.loads(raw)
    _check(type(value) is dict and type(value.get("bundle")) is str)
    identity = value["bundle"]
    _check(
        re.fullmatch("[0-9a-f]{64}", identity)
        and raw == _canonical({"bundle": identity})
    )
    return identity, _verify(directory / identity, identity)


def _publish(obj, hours, output, git):
    files = _bundle(obj, hours)
    identity = _sha(files["manifest.json"])
    root = external_output_path(output)
    channel = root / _sha(_canonical(_channel(obj)))
    destination = channel / identity
    page = destination / "index.html"
    with locked_channel(channel) as recheck:
        prior = _prior(channel)
        if prior and not _advance(prior[1], obj, prior[0] == identity, git):
            return page
        if not destination.exists() and not destination.is_symlink():
            with tempfile.TemporaryDirectory(dir=channel) as staging:
                stage = Path(staging)
                _FS.publish(stage, files, external_output_path, create_directory=False)
                _verify(stage, identity)
                stage.rename(destination)
        _verify(destination, identity)
        recheck()
        atomic_write(channel / "current.json", _canonical({"bundle": identity}))
        return page


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, "Invalid preview arguments. See --help.\n")


def main(argv=None):
    parser = _Parser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--planning-repo", type=Path, required=True)
    parser.add_argument("--planning-sha", required=True)
    parser.add_argument("--as-of", required=True)
    parser.add_argument("--builder-sha", required=True)
    parser.add_argument("--built-at", required=True)
    parser.add_argument("--verification-pin")
    parser.add_argument(
        "--synthetic-issue-url", help="Approved M2 fixture URL (synthetic only)"
    )
    parser.add_argument(
        "--reader", choices=["historical", "current"], default="historical"
    )
    parser.add_argument(
        "--visibility", choices=["local-review", "synthetic"], required=True
    )
    parser.add_argument("--freshness-hours", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        _check(args.freshness_hours > 0)
        output = external_output_path(args.output, args.planning_repo)
        obj = data.rebuild_preview(
            args.planning_repo,
            args.planning_sha,
            args.as_of,
            builder_sha=args.builder_sha,
            built_at_utc=args.built_at,
            visibility=args.visibility,
            verification_pin=args.verification_pin,
            reader=args.reader,
            synthetic_issue_url=args.synthetic_issue_url,
        )
        page = _publish(obj, args.freshness_hours, output, _Git(args.planning_repo))
    except (
        ValueError,
        TypeError,
        KeyError,
        IndexError,
        AttributeError,
        RuntimeError,
        OSError,
        subprocess.SubprocessError,
    ):
        print(
            "Preview unavailable. Check input pins, output and publication order.",
            file=sys.stderr,
        )
        return 1
    print(page)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
