"""Stage an approved snapshot, synthetic rollback or coverage-only withdrawal."""

import argparse
import base64
import hashlib
import os
import time
from pathlib import Path

from . import graph_release, hosted_map, synthetic_pages
from .filesystem import DashboardFilesystem

APPROVED = "6f8ca8b80918c186c9bfeebc31622d8dda6d665c9339ec6b9785976e961140cd"
REFRESH = "4d3ff20f60eee70ee2f9c9cf073a97996e2c67670ce67ba54d23dd358c7e3d14"
ROLLBACK = "bfc53872150841d4b4d54783afa2a0ae219ee2af619851298e76caf69ad8a80b"


def _decode(part: str) -> bytes:
    data = base64.b64decode(part, validate=True)
    if not data or base64.b64encode(data).decode("ascii") != part:
        raise ValueError
    return data


def build(site: Path, fs: DashboardFilesystem, payload: str) -> None:
    if payload == "withdraw":
        root = site / "viewer"
        if root.exists() or root.is_symlink():
            raise FileExistsError("Withdrawal requires a clean coverage site")
        return
    if payload == "synthetic":
        synthetic_pages.build(site, fs, expected=ROLLBACK)
        return
    try:
        if len(payload) > 8192:
            raise ValueError
        html, snapshot = payload.split(".")
        files = {"index.html": _decode(html), "snapshot.json": _decode(snapshot)}
    except ValueError:
        raise ValueError("Invalid Pages release") from None
    synthetic_pages.publish(site, fs, files, expected=(APPROVED, REFRESH), compact=True)


def stage(
    site: Path,
    fs: DashboardFilesystem,
    payload: str,
    expected: str | None,
    *,
    map_generation: str = "",
    rehearsal: str = "",
    release_generation: str = "",
    selection: str = "",
    source: str = "",
    run: str = "",
) -> str:
    """Bind a dispatch to the operator selection, independently of file pins."""
    if not all((site / name).is_file() for name in ("index.html", "coverage.json")):
        raise ValueError("Missing coverage report")
    generation = hashlib.sha256(payload.encode()).hexdigest()
    if expected is not None and generation != expected:
        raise ValueError("Superseded Viewer selection")
    if release_generation and map_generation:
        raise ValueError("Ambiguous graph selection")
    build(site, fs, payload)
    if release_generation:
        graph_release.stage(
            site,
            fs,
            REFRESH,
            graph_release.decode(
                selection, release_generation, source, run, int(time.time())
            ),
        )
    if map_generation:
        hosted_map.stage(site, fs, rehearsal, map_generation, REFRESH)
    return generation


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path)
    print(
        stage(
            parser.parse_args().site,
            DashboardFilesystem(),
            os.environ.pop("VIEWER_RELEASE", ""),
            os.environ.get("EXPECTED_GENERATION"),
            release_generation=os.environ.get("RELEASE_GENERATION", ""),
            selection=os.environ.pop("GRAPH_STAGE", ""),
            source=os.environ.get("SOURCE_SHA", ""),
            run=os.environ.get("COVERAGE_RUN", ""),
            map_generation=os.environ.get("MAP_GENERATION", ""),
            rehearsal=os.environ.pop("MAP_REHEARSAL", ""),
        )
    )
