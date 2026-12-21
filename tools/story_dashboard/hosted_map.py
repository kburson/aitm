"""Stage only the reviewed synthetic D8 inventory alongside Viewer B."""

import base64
import hashlib
import json
import re
from pathlib import Path

from .filesystem import DashboardFilesystem
from .snapshot import external_output_path

# Byte counts in the fixed transfer order. No paths come from the operator.
LENGTHS = {
    "board.js": 1461,
    "dependency-exploration.js": 1846,
    "dependency-graph.js": 1555,
    "dependency-projection.js": 6598,
    "dependency-view.js": 8112,
    "dom.js": 644,
    "hierarchy.js": 947,
    "index.html": 829,
    "map.js": 1311,
    "map.json": 476,
    "style.css": 7900,
}
PIN = "8e92bac037b47a997e88ea8127f4f53e4cf54f39b10285810dfc93d3ae8139bd"


def _digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def validate(value: str, generation: str) -> dict[str, bytes]:
    if not value or _digest(value.encode()) != generation:
        raise ValueError("Superseded map rehearsal")
    nonce, _, body = value.partition(".")
    if len(value) >= 49152 or not re.fullmatch("[a-f0-9]{32}", nonce):
        raise ValueError("Invalid map rehearsal")
    try:
        raw = base64.b64decode(body, validate=True)
    except ValueError:
        raise ValueError("Invalid map encoding") from None
    if len(raw) != sum(LENGTHS.values()) or base64.b64encode(raw).decode() != body:
        raise ValueError("Invalid map payload")
    offset = 0
    files = {}
    for name, size in LENGTHS.items():
        files[name] = raw[offset : offset + size]
        offset += size
    inventory = {k: _digest(v) for k, v in files.items()}
    if _digest(json.dumps(inventory, sort_keys=True).encode()) != PIN:
        raise ValueError("Unapproved map inventory")
    return files


def stage(
    site: Path, fs: DashboardFilesystem, value: str, generation: str, base: str
) -> None:
    """Called only after staging the separately verified Viewer in a fresh site."""
    files = validate(value, generation)
    viewer = site / "viewer"
    target = viewer / "maps"
    if viewer.is_symlink() or target.exists() or target.is_symlink():
        raise FileExistsError("Expected a new map destination")
    if _digest(fs.read_prospective(viewer / "manifest.json", 1024)) != base:
        raise ValueError("Unexpected base Viewer")
    fs.publish(target, files, external_output_path)
