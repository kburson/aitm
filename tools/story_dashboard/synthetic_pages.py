"""Append the reviewed synthetic Viewer control to a fresh coverage artifact."""

import argparse
import hashlib
import json
from html import escape
from pathlib import Path
from string import Template

from .filesystem import DashboardFilesystem
from .snapshot import external_output_path

FIXTURE = Path(__file__).with_suffix(".json")
APPROVED = "03054b04156d443dfb3d97cbe3da3465e320f5bcaba19e0d08370b5fcbd97f1f"


def render(raw: bytes) -> dict[str, bytes]:
    if hashlib.sha256(raw).hexdigest() != APPROVED:
        raise ValueError("Unapproved synthetic Pages fixture")
    fixture = json.loads(raw)
    story = fixture["story"]
    template = Template(DashboardFilesystem().load_utf8(FIXTURE.with_suffix(".html")))
    html = template.substitute(
        title=escape(story["title"]),
        issue=story["id"],
        url=escape(story["url"]),
        state=escape(story["state"]),
        count=story["descendant_count"],
        source=escape(fixture["source"]),
        cutoff=escape(fixture["cutoff"]),
        digest=APPROVED,
    )
    return {"index.html": html.encode(), "fixture.json": raw}


def build(site: Path, fs: DashboardFilesystem, *, expected: str | None = None) -> None:
    files = render(fs.read_prospective(FIXTURE, 1024))
    publish(site, fs, files, expected=expected, compact=False)


def publish(
    site: Path,
    fs: DashboardFilesystem,
    files: dict[str, bytes],
    *,
    expected: str | tuple[str, ...] | None,
    compact: bool,
) -> None:
    """Check the whole manifest before touching the fresh coverage site."""
    root = site / "viewer"
    if root.exists() or root.is_symlink():
        raise FileExistsError("Viewer destination must be new")
    hashes = {name: hashlib.sha256(data).hexdigest() for name, data in files.items()}
    manifest = (
        json.dumps(hashes, sort_keys=True, separators=(",", ":") if compact else None)
        + "\n"
    ).encode()
    digest = hashlib.sha256(manifest).hexdigest()
    pins = (expected,) if isinstance(expected, str) else expected
    if pins is not None and digest not in pins:
        raise ValueError("Invalid Pages release")
    release = root / digest
    fs.publish(release, {**files, "manifest.json": manifest}, external_output_path)
    fs.publish(
        root,
        {"index.html": files["index.html"], "manifest.json": manifest},
        external_output_path,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path)
    build(parser.parse_args().site, DashboardFilesystem())
