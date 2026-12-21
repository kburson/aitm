"""Stage only the approved historical Viewer or its explicit rollback."""

import argparse
import base64
import os
from pathlib import Path

from . import synthetic_pages
from .filesystem import DashboardFilesystem

APPROVED = "6f8ca8b80918c186c9bfeebc31622d8dda6d665c9339ec6b9785976e961140cd"
ROLLBACK = "bfc53872150841d4b4d54783afa2a0ae219ee2af619851298e76caf69ad8a80b"


def _decode(part: str) -> bytes:
    data = base64.b64decode(part, validate=True)
    if not data or base64.b64encode(data).decode("ascii") != part:
        raise ValueError
    return data


def build(site: Path, fs: DashboardFilesystem, payload: str) -> None:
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
    synthetic_pages.publish(site, fs, files, expected=APPROVED, compact=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path)
    build(
        parser.parse_args().site,
        DashboardFilesystem(),
        os.environ.pop("VIEWER_RELEASE", ""),
    )
