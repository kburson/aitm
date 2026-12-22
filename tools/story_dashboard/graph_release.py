"""Manual graph release. Only the environment supplies approved bytes and pins."""

import base64
import hashlib
import json
import re
from pathlib import Path

from .filesystem import DashboardFilesystem
from .hosted_map import LENGTHS
from .map_candidate import ASSETS, render
from .snapshot import external_output_path


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def inventory_pin(entries: dict[str, str]) -> str:
    return _sha(json.dumps(entries, sort_keys=True).encode())


def _render(raw: bytes, expected: str, assets: dict[str, bytes]) -> dict[str, bytes]:
    if _sha(raw) != expected:
        raise ValueError
    packet = json.loads(raw)
    rows = packet["stories"]
    if not isinstance(rows, list) or len(rows) != 3:
        raise ValueError
    records = [
        {
            "schema": "aitm.story/v0",
            "kind": "epic" if i == 0 else "story",
            "id": r["id"],
            "title": r["title"],
            "issue": r["link"],
            "parent": r["parent"],
            "children": r["children"],
            "blocked-by": r["blocked_by"],
        }
        for i, r in enumerate(rows)
    ]
    files = render(
        records,
        ids=tuple(r["id"] for r in rows),
        links=tuple(r["link"] for r in rows),
        cutoff=packet["cutoff"],
        expected=expected,
        assets=assets,
    )
    if files["map.json"] != raw:
        raise ValueError
    return files


def decode(
    value: str, generation: str, source: str, run: str, now: int
) -> tuple[dict[str, bytes], str]:
    """Require a current selection, canonical content and an independent site pin."""
    try:
        if len(value) >= 49152 or _sha(value.encode()) != generation:
            raise ValueError
        nonce, expires, commit, producer, data_pin, site_pin, encoded = value.split(".")
        if not (
            re.fullmatch("[a-f0-9]{32}", nonce)
            and re.fullmatch("[1-9][0-9]{9}", expires)
            and int(expires) > now
            and re.fullmatch("[a-f0-9]{40}", commit)
            and commit == source
            and re.fullmatch("[1-9][0-9]{0,18}", producer)
            and producer == run
            and re.fullmatch("[a-f0-9]{64}", site_pin)
        ):
            raise ValueError
        payload = base64.b64decode(encoded, validate=True)
        if base64.b64encode(payload).decode() != encoded:
            raise ValueError
        assets = {}
        offset = 0
        for name in sorted(ASSETS):
            end = offset + LENGTHS[name]
            assets[name] = payload[offset:end]
            offset = end
        return _render(payload[offset:], data_pin, assets), site_pin
    except (KeyError, ValueError, TypeError, RecursionError):
        raise ValueError("Invalid graph release") from None


def stage(
    site: Path,
    fs: DashboardFilesystem,
    base: str,
    selection: tuple[dict[str, bytes], str],
) -> None:
    files, pin = selection
    viewer = site / "viewer"
    target = viewer / "maps"
    if (
        site.is_symlink()
        or viewer.is_symlink()
        or target.exists()
        or target.is_symlink()
    ):
        raise ValueError("Expected fresh graph destination")
    if _sha(fs.read_prospective(viewer / "manifest.json", 1024)) != base:
        raise ValueError("Unexpected Viewer")
    fs.publish(target, files, external_output_path)
    if inventory_pin(fs.site_digests(site)) != pin:
        raise ValueError("Unapproved site inventory")
